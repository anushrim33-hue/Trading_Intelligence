"""Fast vectorized Parquet cache builder for the trading terminal.

Reads official NSE bhavcopy ZIPs under data/raw/nse/ strictly read-only.
Filters to EQ series only, normalizes LEGACY_13COL and CM_UDIFF_34COL formats,
deduplicates by (trade_date, isin, series), and writes:
  data/warehouse/nse_daily_eq_cache.parquet
"""

from __future__ import annotations

import io
import sys
import time
import zipfile
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RAW_NSE_DIR = ROOT / "data" / "raw" / "nse"
OUT_PARQUET = ROOT / "data" / "warehouse" / "nse_daily_eq_cache.parquet"

LEGACY_REQUIRED = {
    "SYMBOL", "SERIES", "OPEN", "HIGH", "LOW", "CLOSE", "PREVCLOSE",
    "TOTTRDQTY", "TOTTRDVAL", "TIMESTAMP", "ISIN",
}
UDIFF_REQUIRED = {
    "TradDt", "ISIN", "TckrSymb", "SctySrs", "OpnPric", "HghPric",
    "LwPric", "ClsPric", "PrvsClsgPric", "TtlTradgVol", "TtlTrfVal",
}


def find_bhavcopy_zips() -> list[Path]:
    candidates: list[Path] = []
    for folder in (
        RAW_NSE_DIR / "daily_bhavcopy",
        RAW_NSE_DIR,
        RAW_NSE_DIR / "identity_evidence",
    ):
        if not folder.exists():
            continue
        if folder == RAW_NSE_DIR:
            candidates.extend(sorted(folder.glob("*.zip")))
        else:
            candidates.extend(sorted(folder.rglob("*.zip")))

    seen_names: set[str] = set()
    unique: list[Path] = []
    for p in candidates:
        low = p.name.lower()
        if "bhav" not in low or low in seen_names:
            continue
        seen_names.add(low)
        unique.append(p)
    return unique


def parse_legacy_dates(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.title()
    dt = pd.to_datetime(s, format="%d-%b-%Y", errors="coerce")
    na_mask = dt.isna()
    if na_mask.any():
        dt.loc[na_mask] = pd.to_datetime(s.loc[na_mask], format="%d-%b-%y", errors="coerce")
    return dt.dt.strftime("%Y-%m-%d")


def read_zip_eq(zip_path: Path) -> pd.DataFrame | None:
    with zipfile.ZipFile(zip_path, "r") as zf:
        csv_names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if not csv_names:
            return None
        raw = zf.read(csv_names[0])

    df = pd.read_csv(io.BytesIO(raw), low_memory=False)
    df.columns = [str(c).strip() for c in df.columns]
    cols = set(df.columns)

    if UDIFF_REQUIRED.issubset(cols):
        out = pd.DataFrame({
            "trade_date": df["TradDt"].astype(str).str.strip(),
            "symbol": df["TckrSymb"].astype(str).str.strip().str.upper(),
            "isin": df["ISIN"].astype(str).str.strip().str.upper(),
            "series": df["SctySrs"].astype(str).str.strip().str.upper(),
            "open": pd.to_numeric(df["OpnPric"], errors="coerce"),
            "high": pd.to_numeric(df["HghPric"], errors="coerce"),
            "low": pd.to_numeric(df["LwPric"], errors="coerce"),
            "close": pd.to_numeric(df["ClsPric"], errors="coerce"),
            "prev_close": pd.to_numeric(df["PrvsClsgPric"], errors="coerce"),
            "volume": pd.to_numeric(df["TtlTradgVol"], errors="coerce"),
            "turnover": pd.to_numeric(df["TtlTrfVal"], errors="coerce"),
            "trades": pd.to_numeric(df["TtlNbOfTdfsExctd"], errors="coerce").fillna(0).astype("int64")
            if "TtlNbOfTdfsExctd" in cols
            else 0,
            "source_format": "CM_UDIFF_34COL",
        })
    elif LEGACY_REQUIRED.issubset(cols):
        out = pd.DataFrame({
            "trade_date": parse_legacy_dates(df["TIMESTAMP"]),
            "symbol": df["SYMBOL"].astype(str).str.strip().str.upper(),
            "isin": df["ISIN"].astype(str).str.strip().str.upper(),
            "series": df["SERIES"].astype(str).str.strip().str.upper(),
            "open": pd.to_numeric(df["OPEN"], errors="coerce"),
            "high": pd.to_numeric(df["HIGH"], errors="coerce"),
            "low": pd.to_numeric(df["LOW"], errors="coerce"),
            "close": pd.to_numeric(df["CLOSE"], errors="coerce"),
            "prev_close": pd.to_numeric(df["PREVCLOSE"], errors="coerce"),
            "volume": pd.to_numeric(df["TOTTRDQTY"], errors="coerce"),
            "turnover": pd.to_numeric(df["TOTTRDVAL"], errors="coerce"),
            "trades": pd.to_numeric(df["TOTALTRADES"], errors="coerce").fillna(0).astype("int64")
            if "TOTALTRADES" in cols
            else 0,
            "source_format": "LEGACY_13COL",
        })
    else:
        return None

    out = out[out["series"] == "EQ"]
    out = out.dropna(subset=["trade_date", "symbol", "isin", "open", "high", "low", "close"])
    out = out[
        (out["open"] > 0)
        & (out["high"] > 0)
        & (out["low"] > 0)
        & (out["close"] > 0)
        & (out["high"] >= out["low"])
        & (out["high"] >= out["open"])
        & (out["high"] >= out["close"])
        & (out["low"] <= out["open"])
        & (out["low"] <= out["close"])
    ]
    out["prev_close"] = out["prev_close"].fillna(0.0)
    out["volume"] = out["volume"].fillna(0.0)
    out["turnover"] = out["turnover"].fillna(0.0)
    return out


def main() -> int:
    t0 = time.time()
    zips = find_bhavcopy_zips()
    print(f"Found {len(zips)} unique bhavcopy ZIP files.", flush=True)
    frames: list[pd.DataFrame] = []
    processed = 0
    for idx, zp in enumerate(zips, start=1):
        try:
            f = read_zip_eq(zp)
            if f is not None and not f.empty:
                frames.append(f)
            processed += 1
        except Exception as exc:
            print(f"WARN: skipped {zp.name}: {exc}", file=sys.stderr, flush=True)
        if idx % 400 == 0:
            print(f"  ...processed {idx}/{len(zips)} ({time.time() - t0:.1f}s)", flush=True)

    full = pd.concat(frames, ignore_index=True)
    before = len(full)
    full.drop_duplicates(subset=["trade_date", "isin", "series"], keep="first", inplace=True)
    full.sort_values(["symbol", "trade_date"], inplace=True)

    OUT_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pandas(full, preserve_index=False), OUT_PARQUET, compression="zstd")

    elapsed = time.time() - t0
    size_mb = OUT_PARQUET.stat().st_size / (1024 * 1024)
    print(
        f"Done in {elapsed:.1f}s | ZIPs: {processed}/{len(zips)} | "
        f"EQ rows: {len(full):,} (deduped {before - len(full):,}) | "
        f"Dates: {full['trade_date'].min()} -> {full['trade_date'].max()} "
        f"({full['trade_date'].nunique()} sessions) | "
        f"Symbols: {full['symbol'].nunique():,} | ISINs: {full['isin'].nunique():,} | "
        f"File: {OUT_PARQUET} ({size_mb:.2f} MB)",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
