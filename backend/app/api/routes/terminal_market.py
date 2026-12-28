"""Read-only Trading Terminal Market Data API backed by local NSE archives.

Data sources (strictly read-only, zero fabrication):
- NSE daily equity bhavcopy cache: data/warehouse/nse_daily_eq_cache.parquet
  (built from official raw ZIPs under data/raw/nse/ with EQ series only).
- Nifty 500 TRI historical CSVs: data/raw/nifty_indices/tri_2017_2026/*.csv
- Verified anchor metadata: data/processed/historical_universe/anchors/nifty500_anchor_2022-03-31.json
"""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import duckdb
import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/terminal", tags=["terminal"])

REPO_ROOT = Path(__file__).resolve().parents[4]
PARQUET_PATH = REPO_ROOT / "data" / "warehouse" / "nse_daily_eq_cache.parquet"
TRI_DIR = REPO_ROOT / "data" / "raw" / "nifty_indices" / "tri_2017_2026"
ANCHOR_PATH = (
    REPO_ROOT
    / "data"
    / "processed"
    / "historical_universe"
    / "anchors"
    / "nifty500_anchor_2022-03-31.json"
)

TIMEFRAME_DAYS: dict[str, int | None] = {
    "1D": 1,
    "1W": 7,
    "1M": 31,
    "3M": 93,
    "6M": 186,
    "1Y": 366,
    "5Y": 1827,
    "ALL": None,
}


def _safe_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return round(f, 4)


def _parquet_exists() -> bool:
    return PARQUET_PATH.exists() and PARQUET_PATH.stat().st_size > 0


def _parquet_sql_path() -> str:
    return str(PARQUET_PATH).replace("\\", "/").replace("'", "''")


@lru_cache(maxsize=1)
def _load_anchor_metadata() -> tuple[dict[str, dict[str, Any]], set[str], set[str], str | None]:
    """Load verified anchor metadata for Nifty 500 names/industries/weights."""
    if not ANCHOR_PATH.exists():
        return {}, set(), set(), None
    raw = json.loads(ANCHOR_PATH.read_text(encoding="utf-8"))
    snapshot_date = raw.get("snapshot_date")
    meta: dict[str, dict[str, Any]] = {}
    rows = raw.get("constituents") or []
    for r in rows:
        sym = str(r.get("symbol") or "").strip().upper()
        if not sym:
            continue
        meta[sym] = {
            "symbol": sym,
            "security_name": r.get("security_name") or sym,
            "industry": r.get("industry") or "Unclassified",
            "weight_pct": _safe_float(r.get("weight_pct")) or 0.0,
            "index_mcap_cr": _safe_float(r.get("index_mcap_cr")),
            "isin": r.get("isin"),
            "snapshot_date": snapshot_date,
        }
    nifty500_syms = set(meta.keys())
    ranked = sorted(meta.values(), key=lambda x: x["weight_pct"], reverse=True)
    nifty50_syms = {r["symbol"] for r in ranked[:50]}
    return meta, nifty500_syms, nifty50_syms, snapshot_date


@lru_cache(maxsize=1)
def _load_nifty500_tri() -> list[dict[str, Any]]:
    """Load all official Nifty 500 TRI historical daily observations."""
    if not TRI_DIR.exists():
        return []
    by_date: dict[str, dict[str, Any]] = {}
    for csv_path in sorted(TRI_DIR.glob("*.csv")):
        with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                date_raw = (row.get("Date") or "").strip()
                tri_raw = (row.get("Total Returns Index") or "").strip()
                ntr_raw = (row.get("Net Total Return Index") or "").strip()
                if not date_raw or not tri_raw:
                    continue
                try:
                    dt = datetime.strptime(date_raw, "%d %b %Y").strftime("%Y-%m-%d")
                    tri = float(tri_raw)
                    ntr = float(ntr_raw) if ntr_raw else None
                except ValueError:
                    continue
                by_date[dt] = {"time": dt, "value": round(tri, 2), "ntr": round(ntr, 2) if ntr else None}
    return [by_date[k] for k in sorted(by_date.keys())]


def _query_latest_snapshot_df() -> tuple[pd.DataFrame, str, dict[str, Any]]:
    if not _parquet_exists():
        raise HTTPException(
            status_code=503,
            detail="Terminal market cache not found. Run scripts/build_terminal_market_cache.py.",
        )
    pp = _parquet_sql_path()
    con = duckdb.connect(":memory:")
    try:
        stats = con.execute(
            f"""
            SELECT
                MIN(trade_date) AS min_date,
                MAX(trade_date) AS max_date,
                COUNT(DISTINCT trade_date) AS sessions,
                COUNT(DISTINCT symbol) AS symbols,
                COUNT(*) AS rows
            FROM read_parquet('{pp}')
            """
        ).fetchone()
        min_date, max_date, sessions, symbols, total_rows = stats
        df = con.execute(
            f"""
            SELECT
                trade_date, symbol, isin, series,
                open, high, low, close, prev_close,
                volume, turnover, trades, source_format
            FROM read_parquet('{pp}')
            WHERE trade_date = '{max_date}'
            QUALIFY ROW_NUMBER() OVER (PARTITION BY symbol ORDER BY turnover DESC) = 1
            ORDER BY turnover DESC
            """
        ).fetchdf()
    finally:
        con.close()

    meta_dict = {
        "min_date": min_date,
        "max_date": max_date,
        "sessions": int(sessions),
        "symbols": int(symbols),
        "rows": int(total_rows),
    }
    return df, str(max_date), meta_dict


def _compute_indicators(closes: pd.Series) -> dict[str, pd.Series]:
    sma20 = closes.rolling(20, min_periods=20).mean()
    sma50 = closes.rolling(50, min_periods=50).mean()
    sma200 = closes.rolling(200, min_periods=200).mean()
    ema20 = closes.ewm(span=20, adjust=False, min_periods=20).mean()

    delta = closes.diff()
    gain = delta.clip(lower=0.0)
    loss = -delta.clip(upper=0.0)
    avg_gain = gain.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi14 = 100.0 - (100.0 / (1.0 + rs))
    rsi14 = rsi14.where(avg_loss != 0.0, 100.0)
    rsi14 = rsi14.where(~((avg_gain == 0.0) & (avg_loss == 0.0)), 50.0)

    ema12 = closes.ewm(span=12, adjust=False, min_periods=12).mean()
    ema26 = closes.ewm(span=26, adjust=False, min_periods=26).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False, min_periods=9).mean()
    macd_hist = macd - macd_signal

    bb_mid = sma20
    bb_std = closes.rolling(20, min_periods=20).std(ddof=0)
    bb_upper = bb_mid + 2.0 * bb_std
    bb_lower = bb_mid - 2.0 * bb_std

    return {
        "sma20": sma20,
        "sma50": sma50,
        "sma200": sma200,
        "ema20": ema20,
        "rsi14": rsi14,
        "macd": macd,
        "macd_signal": macd_signal,
        "macd_hist": macd_hist,
        "bb_upper": bb_upper,
        "bb_middle": bb_mid,
        "bb_lower": bb_lower,
    }


@router.get("/summary", summary="Market summary strip and breadth from official local NSE archives")
def get_terminal_summary() -> dict[str, Any]:
    df, max_date, meta_dict = _query_latest_snapshot_df()
    _, _, _, anchor_date = _load_anchor_metadata()

    valid_prev = df[df["prev_close"] > 0]
    diff = valid_prev["close"] - valid_prev["prev_close"]
    advancers = int((diff > 0).sum())
    decliners = int((diff < 0).sum())
    unchanged = int((diff == 0).sum())
    ad_ratio = round(advancers / decliners, 2) if decliners > 0 else None
    total_volume = float(df["volume"].sum())
    total_turnover_cr = round(float(df["turnover"].sum()) / 1e7, 2)

    tri_rows = _load_nifty500_tri()
    nifty500_tri: dict[str, Any] = {
        "status": "DATA UNAVAILABLE",
        "value": None,
        "prev_value": None,
        "change": None,
        "change_pct": None,
        "date": None,
        "source": "data/raw/nifty_indices/tri_2017_2026/",
    }
    if len(tri_rows) >= 2:
        latest = tri_rows[-1]
        prev = tri_rows[-2]
        chg = latest["value"] - prev["value"]
        chg_pct = (chg / prev["value"] * 100.0) if prev["value"] else None
        nifty500_tri = {
            "status": "ARCHIVE_EOD",
            "symbol": "NIFTY500_TRI",
            "name": "Nifty 500 TRI",
            "value": latest["value"],
            "prev_value": prev["value"],
            "change": round(chg, 2),
            "change_pct": round(chg_pct, 2) if chg_pct is not None else None,
            "date": latest["time"],
            "ntr": latest.get("ntr"),
            "source": "Official Nifty Indices TRI CSV (2017–2026)",
        }

    return {
        "data_mode": "HISTORICAL_EOD_ARCHIVE",
        "live_feed_connected": False,
        "last_data_date": max_date,
        "date_range_start": meta_dict["min_date"],
        "date_range_end": meta_dict["max_date"],
        "total_sessions": meta_dict["sessions"],
        "total_symbols": meta_dict["symbols"],
        "total_eq_rows": meta_dict["rows"],
        "anchor_snapshot_date": anchor_date,
        "indices": {
            "nifty50": {
                "name": "Nifty 50",
                "status": "DATA UNAVAILABLE",
                "value": None,
                "change": None,
                "change_pct": None,
                "note": "No local historical archive for Nifty 50 index level.",
            },
            "nifty500_tri": nifty500_tri,
            "nifty_bank": {
                "name": "Nifty Bank",
                "status": "DATA UNAVAILABLE",
                "value": None,
                "change": None,
                "change_pct": None,
                "note": "No local historical archive for Nifty Bank index level.",
            },
        },
        "breadth": {
            "date": max_date,
            "advancers": advancers,
            "decliners": decliners,
            "unchanged": unchanged,
            "evaluated": int(len(valid_prev)),
            "ad_ratio": ad_ratio,
            "total_volume": int(total_volume),
            "total_turnover_cr": total_turnover_cr,
        },
    }


def _enrich_and_filter_rows(
    df: pd.DataFrame,
    *,
    universe: str = "all",
    search: str = "",
    industry: str = "",
    change_filter: str = "all",
    min_price: float | None = None,
    max_price: float | None = None,
    min_volume: float | None = None,
) -> tuple[list[dict[str, Any]], str | None]:
    meta, nifty500_syms, nifty50_syms, anchor_date = _load_anchor_metadata()
    q = search.strip().upper()
    ind_q = industry.strip().lower()

    results: list[dict[str, Any]] = []
    for row in df.itertuples(index=False):
        sym = str(row.symbol).upper()
        if universe == "nifty50" and sym not in nifty50_syms:
            continue
        if universe == "nifty500" and sym not in nifty500_syms:
            continue

        m = meta.get(sym)
        sec_name = m["security_name"] if m else sym
        ind_name = m["industry"] if m else "Unclassified"
        weight_pct = m["weight_pct"] if m else None

        if q and q not in sym and q not in sec_name.upper():
            continue
        if ind_q and ind_q != "all" and ind_q != ind_name.lower():
            continue

        close_p = float(row.close)
        prev_p = float(row.prev_close)
        vol = float(row.volume)
        chg = close_p - prev_p if prev_p > 0 else 0.0
        chg_pct = (chg / prev_p * 100.0) if prev_p > 0 else None

        if change_filter == "gainers" and (chg_pct is None or chg_pct <= 0):
            continue
        if change_filter == "losers" and (chg_pct is None or chg_pct >= 0):
            continue
        if min_price is not None and close_p < min_price:
            continue
        if max_price is not None and close_p > max_price:
            continue
        if min_volume is not None and vol < min_volume:
            continue

        results.append({
            "symbol": sym,
            "security_name": sec_name,
            "isin": str(row.isin),
            "series": str(row.series),
            "industry": ind_name,
            "weight_pct": weight_pct,
            "in_anchor_nifty500": sym in nifty500_syms,
            "in_anchor_nifty50_top_wt": sym in nifty50_syms,
            "trade_date": str(row.trade_date),
            "open": round(float(row.open), 2),
            "high": round(float(row.high), 2),
            "low": round(float(row.low), 2),
            "close": round(close_p, 2),
            "prev_close": round(prev_p, 2),
            "change": round(chg, 2),
            "change_pct": round(chg_pct, 2) if chg_pct is not None else None,
            "volume": int(vol),
            "turnover_cr": round(float(row.turnover) / 1e7, 2),
            "trades": int(row.trades) if row.trades else 0,
        })
    return results, anchor_date


@router.get("/watchlist", summary="Searchable stock watchlist from latest NSE EQ bhavcopy")
def get_terminal_watchlist(
    universe: Literal["all", "nifty500", "nifty50"] = Query("nifty500"),
    search: str = Query("", max_length=64),
    sort: Literal["turnover", "volume", "change_pct", "symbol", "weight"] = Query("weight"),
    order: Literal["asc", "desc"] = Query("desc"),
    limit: int = Query(150, ge=1, le=600),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    df, max_date, _ = _query_latest_snapshot_df()
    items, anchor_date = _enrich_and_filter_rows(df, universe=universe, search=search)

    reverse = order == "desc"
    if sort == "symbol":
        items.sort(key=lambda x: x["symbol"], reverse=reverse)
    elif sort == "volume":
        items.sort(key=lambda x: x["volume"], reverse=reverse)
    elif sort == "change_pct":
        items.sort(key=lambda x: (x["change_pct"] is not None, x["change_pct"] or -1e9), reverse=reverse)
    elif sort == "weight":
        items.sort(
            key=lambda x: (x["weight_pct"] is not None, x["weight_pct"] or -1.0, x["turnover_cr"]),
            reverse=reverse,
        )
    else:
        items.sort(key=lambda x: x["turnover_cr"], reverse=reverse)

    total = len(items)
    page = items[offset : offset + limit]

    note = None
    if universe == "nifty50":
        note = f"Top 50 constituents by index weight from verified anchor snapshot ({anchor_date}); NOT a live Nifty 50 list."
    elif universe == "nifty500":
        note = f"Constituent filter uses verified Nifty 500 anchor snapshot ({anchor_date}); NOT a live index constituent list."

    return {
        "trade_date": max_date,
        "universe": universe,
        "anchor_snapshot_date": anchor_date,
        "universe_note": note,
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": page,
    }


@router.get("/screener", summary="Filter and screen NSE EQ stocks on latest archived session")
def get_terminal_screener(
    universe: Literal["all", "nifty500", "nifty50"] = Query("all"),
    search: str = Query("", max_length=64),
    industry: str = Query("all", max_length=120),
    change_filter: Literal["all", "gainers", "losers"] = Query("all"),
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    min_volume: float | None = Query(None, ge=0),
    sort: Literal["turnover", "volume", "change_pct", "close", "symbol"] = Query("turnover"),
    order: Literal["asc", "desc"] = Query("desc"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    df, max_date, _ = _query_latest_snapshot_df()
    meta, _, _, anchor_date = _load_anchor_metadata()
    industries = sorted({m["industry"] for m in meta.values() if m.get("industry")})

    items, _ = _enrich_and_filter_rows(
        df,
        universe=universe,
        search=search,
        industry=industry,
        change_filter=change_filter,
        min_price=min_price,
        max_price=max_price,
        min_volume=min_volume,
    )
    reverse = order == "desc"
    if sort == "symbol":
        items.sort(key=lambda x: x["symbol"], reverse=reverse)
    elif sort == "volume":
        items.sort(key=lambda x: x["volume"], reverse=reverse)
    elif sort == "close":
        items.sort(key=lambda x: x["close"], reverse=reverse)
    elif sort == "change_pct":
        items.sort(key=lambda x: (x["change_pct"] is not None, x["change_pct"] or -1e9), reverse=reverse)
    else:
        items.sort(key=lambda x: x["turnover_cr"], reverse=reverse)

    total = len(items)
    return {
        "trade_date": max_date,
        "anchor_snapshot_date": anchor_date,
        "industries": industries,
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": items[offset : offset + limit],
    }


@router.get("/history/{symbol}", summary="Historical daily OHLCV and computed technical indicators")
def get_terminal_history(
    symbol: str,
    timeframe: Literal["1D", "1W", "1M", "3M", "6M", "1Y", "5Y", "ALL"] = Query("1Y"),
) -> dict[str, Any]:
    sym = symbol.strip().upper()
    if not sym:
        raise HTTPException(status_code=400, detail="Symbol is required.")

    # Special index series: Official Nifty 500 TRI (daily close level only — no OHLC fabricated)
    if sym == "NIFTY500_TRI":
        tri_rows = _load_nifty500_tri()
        if not tri_rows:
            raise HTTPException(status_code=404, detail="Nifty 500 TRI archive not found.")
        df_tri = pd.DataFrame(tri_rows)
        df_tri["close"] = df_tri["value"].astype(float)
        ind = _compute_indicators(df_tri["close"])
        last_dt = datetime.strptime(tri_rows[-1]["time"], "%Y-%m-%d")
        days = TIMEFRAME_DAYS[timeframe]
        if days is not None:
            cutoff = (last_dt - timedelta(days=days)).strftime("%Y-%m-%d")
            mask = df_tri["time"] >= cutoff
        else:
            mask = pd.Series([True] * len(df_tri))
        sliced = df_tri[mask]
        bars = []
        for i in sliced.index:
            r = df_tri.loc[i]
            bars.append({
                "time": str(r["time"]),
                "open": _safe_float(r["close"]),
                "high": _safe_float(r["close"]),
                "low": _safe_float(r["close"]),
                "close": _safe_float(r["close"]),
                "volume": None,
                "sma20": _safe_float(ind["sma20"].iloc[i]),
                "sma50": _safe_float(ind["sma50"].iloc[i]),
                "sma200": _safe_float(ind["sma200"].iloc[i]),
                "ema20": _safe_float(ind["ema20"].iloc[i]),
                "rsi14": _safe_float(ind["rsi14"].iloc[i]),
                "macd": _safe_float(ind["macd"].iloc[i]),
                "macd_signal": _safe_float(ind["macd_signal"].iloc[i]),
                "macd_hist": _safe_float(ind["macd_hist"].iloc[i]),
                "bb_upper": _safe_float(ind["bb_upper"].iloc[i]),
                "bb_middle": _safe_float(ind["bb_middle"].iloc[i]),
                "bb_lower": _safe_float(ind["bb_lower"].iloc[i]),
            })
        return {
            "symbol": "NIFTY500_TRI",
            "series_type": "INDEX_CLOSE_ONLY",
            "timeframe": timeframe,
            "granularity": "DAILY_EOD",
            "granularity_note": "Official Nifty 500 Total Returns Index daily close (no intraday or OHLC range in source CSV).",
            "source": "data/raw/nifty_indices/tri_2017_2026/",
            "total_history_bars": len(df_tri),
            "returned_bars": len(bars),
            "indicator_availability": {
                k: int(ind[k].notna().sum()) > 0 for k in ind
            },
            "bars": bars,
        }

    if not _parquet_exists():
        raise HTTPException(
            status_code=503,
            detail="Terminal market cache not found. Run scripts/build_terminal_market_cache.py.",
        )
    pp = _parquet_sql_path()
    con = duckdb.connect(":memory:")
    try:
        df = con.execute(
            f"""
            SELECT trade_date, isin, series, open, high, low, close, prev_close, volume, turnover, trades
            FROM read_parquet('{pp}')
            WHERE symbol = ?
            ORDER BY trade_date ASC
            """,
            [sym],
        ).fetchdf()
    finally:
        con.close()

    if df.empty:
        raise HTTPException(status_code=404, detail=f"No archived EQ history found for symbol '{sym}'.")

    # Deduplicate same trade_date if symbol changed ISIN historically (keep highest turnover)
    df.sort_values(["trade_date", "turnover"], ascending=[True, False], inplace=True)
    df.drop_duplicates(subset=["trade_date"], keep="first", inplace=True)
    df.reset_index(drop=True, inplace=True)

    ind = _compute_indicators(df["close"].astype(float))
    total_bars = len(df)

    last_dt = datetime.strptime(str(df["trade_date"].iloc[-1]), "%Y-%m-%d")
    days = TIMEFRAME_DAYS[timeframe]
    if days is not None:
        cutoff = (last_dt - timedelta(days=days)).strftime("%Y-%m-%d")
        mask = df["trade_date"] >= cutoff
    else:
        mask = pd.Series([True] * len(df))

    sliced = df[mask]
    granularity_note = None
    if timeframe == "1D":
        granularity_note = (
            "Daily EOD bhavcopy data only — no intraday 1m/5m feed is connected. "
            "Showing latest available trading session without fabricating intraday bars."
        )

    bars: list[dict[str, Any]] = []
    for i in sliced.index:
        r = df.loc[i]
        bars.append({
            "time": str(r["trade_date"]),
            "open": round(float(r["open"]), 2),
            "high": round(float(r["high"]), 2),
            "low": round(float(r["low"]), 2),
            "close": round(float(r["close"]), 2),
            "prev_close": round(float(r["prev_close"]), 2),
            "volume": int(r["volume"]),
            "turnover_cr": round(float(r["turnover"]) / 1e7, 2),
            "sma20": _safe_float(ind["sma20"].iloc[i]),
            "sma50": _safe_float(ind["sma50"].iloc[i]),
            "sma200": _safe_float(ind["sma200"].iloc[i]),
            "ema20": _safe_float(ind["ema20"].iloc[i]),
            "rsi14": _safe_float(ind["rsi14"].iloc[i]),
            "macd": _safe_float(ind["macd"].iloc[i]),
            "macd_signal": _safe_float(ind["macd_signal"].iloc[i]),
            "macd_hist": _safe_float(ind["macd_hist"].iloc[i]),
            "bb_upper": _safe_float(ind["bb_upper"].iloc[i]),
            "bb_middle": _safe_float(ind["bb_middle"].iloc[i]),
            "bb_lower": _safe_float(ind["bb_lower"].iloc[i]),
        })

    return {
        "symbol": sym,
        "isin": str(df["isin"].iloc[-1]),
        "series": "EQ",
        "series_type": "EQUITY_OHLCV",
        "timeframe": timeframe,
        "granularity": "DAILY_EOD",
        "granularity_note": granularity_note,
        "source": "Official NSE Daily Equity Bhavcopy (data/warehouse/nse_daily_eq_cache.parquet)",
        "price_adjustment": "UNADJUSTED_RAW_BHAVCOPY",
        "total_history_bars": total_bars,
        "returned_bars": len(bars),
        "first_date": str(df["trade_date"].iloc[0]),
        "last_date": str(df["trade_date"].iloc[-1]),
        "indicator_availability": {
            "sma20": total_bars >= 20,
            "sma50": total_bars >= 50,
            "sma200": total_bars >= 200,
            "ema20": total_bars >= 20,
            "rsi14": total_bars >= 15,
            "macd": total_bars >= 35,
            "bollinger": total_bars >= 20,
        },
        "bars": bars,
    }


@router.get("/instrument/{symbol}", summary="Detailed instrument snapshot and archive stats")
def get_terminal_instrument(symbol: str) -> dict[str, Any]:
    sym = symbol.strip().upper()
    if sym == "NIFTY500_TRI":
        tri = _load_nifty500_tri()
        if not tri:
            raise HTTPException(status_code=404, detail="Nifty 500 TRI archive not found.")
        latest = tri[-1]
        prev = tri[-2] if len(tri) >= 2 else latest
        chg = latest["value"] - prev["value"]
        chg_pct = (chg / prev["value"] * 100.0) if prev["value"] else None
        last_252 = tri[-252:]
        high_52w = max(r["value"] for r in last_252)
        low_52w = min(r["value"] for r in last_252)
        return {
            "symbol": "NIFTY500_TRI",
            "security_name": "Nifty 500 Total Returns Index",
            "isin": None,
            "series": "INDEX",
            "industry": "Broad Market Index",
            "trade_date": latest["time"],
            "close": latest["value"],
            "prev_close": prev["value"],
            "change": round(chg, 2),
            "change_pct": round(chg_pct, 2) if chg_pct is not None else None,
            "open": None,
            "high": None,
            "low": None,
            "volume": None,
            "turnover_cr": None,
            "high_52w": high_52w,
            "low_52w": low_52w,
            "avg_vol_20d": None,
            "total_sessions": len(tri),
            "first_date": tri[0]["time"],
            "last_date": latest["time"],
            "returns": {
                "1M": round((latest["value"] / tri[-22]["value"] - 1) * 100, 2) if len(tri) >= 22 else None,
                "3M": round((latest["value"] / tri[-64]["value"] - 1) * 100, 2) if len(tri) >= 64 else None,
                "1Y": round((latest["value"] / tri[-252]["value"] - 1) * 100, 2) if len(tri) >= 252 else None,
            },
            "price_adjustment": "TOTAL_RETURNS_INDEX",
            "source": "Official Nifty Indices TRI CSV (2017–2026)",
        }

    if not _parquet_exists():
        raise HTTPException(status_code=503, detail="Terminal market cache not found.")
    pp = _parquet_sql_path()
    con = duckdb.connect(":memory:")
    try:
        df = con.execute(
            f"""
            SELECT trade_date, isin, series, open, high, low, close, prev_close, volume, turnover, trades
            FROM read_parquet('{pp}')
            WHERE symbol = ?
            ORDER BY trade_date ASC
            """,
            [sym],
        ).fetchdf()
    finally:
        con.close()

    if df.empty:
        raise HTTPException(status_code=404, detail=f"Instrument '{sym}' not found in archive.")

    df.sort_values(["trade_date", "turnover"], ascending=[True, False], inplace=True)
    df.drop_duplicates(subset=["trade_date"], keep="first", inplace=True)
    df.reset_index(drop=True, inplace=True)

    meta, nifty500_syms, nifty50_syms, anchor_date = _load_anchor_metadata()
    m = meta.get(sym)
    last = df.iloc[-1]
    close_p = float(last["close"])
    prev_p = float(last["prev_close"])
    chg = close_p - prev_p if prev_p > 0 else 0.0
    chg_pct = (chg / prev_p * 100.0) if prev_p > 0 else None

    tail_252 = df.tail(252)
    tail_20 = df.tail(20)
    n = len(df)
    closes = df["close"].astype(float)

    def _ret(lookback: int) -> float | None:
        if n <= lookback:
            return None
        base = float(closes.iloc[-(lookback + 1)])
        return round((close_p / base - 1.0) * 100.0, 2) if base > 0 else None

    return {
        "symbol": sym,
        "security_name": m["security_name"] if m else sym,
        "isin": str(last["isin"]),
        "series": str(last["series"]),
        "industry": m["industry"] if m else "Unclassified",
        "weight_pct": m["weight_pct"] if m else None,
        "in_anchor_nifty500": sym in nifty500_syms,
        "in_anchor_nifty50_top_wt": sym in nifty50_syms,
        "anchor_snapshot_date": anchor_date,
        "trade_date": str(last["trade_date"]),
        "open": round(float(last["open"]), 2),
        "high": round(float(last["high"]), 2),
        "low": round(float(last["low"]), 2),
        "close": round(close_p, 2),
        "prev_close": round(prev_p, 2),
        "change": round(chg, 2),
        "change_pct": round(chg_pct, 2) if chg_pct is not None else None,
        "volume": int(last["volume"]),
        "turnover_cr": round(float(last["turnover"]) / 1e7, 2),
        "trades": int(last["trades"]) if last["trades"] else 0,
        "high_52w": round(float(tail_252["high"].max()), 2),
        "low_52w": round(float(tail_252["low"].min()), 2),
        "avg_vol_20d": int(tail_20["volume"].mean()),
        "total_sessions": n,
        "first_date": str(df["trade_date"].iloc[0]),
        "last_date": str(last["trade_date"]),
        "returns": {
            "1M": _ret(21),
            "3M": _ret(63),
            "1Y": _ret(252),
        },
        "price_adjustment": "UNADJUSTED_RAW_BHAVCOPY",
        "source": "Official NSE Daily Equity Bhavcopy",
    }
