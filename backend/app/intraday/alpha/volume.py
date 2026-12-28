"""Category 2: Intraday Volume & Order-Flow Intelligence (I11–I20, 20%)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.base import build_intraday_frame, make_intraday_na, prepare_completed_bars
from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult


def compute_intraday_volume_factors(
    bars_df: pd.DataFrame,
    as_of: str | pd.Timestamp,
) -> dict[str, IntradayFactorResult]:
    df = prepare_completed_bars(bars_df, as_of=as_of)
    if df.empty:
        return {f"I{n:02d}": make_intraday_na(f"I{n:02d}", "No completed bars.", as_of=str(as_of)) for n in range(11, 21)}

    syms = sorted(df["symbol"].unique().tolist())
    buckets: dict[str, list[dict[str, object]]] = {f"I{n:02d}": [] for n in range(11, 17)}

    for sym, grp in df.groupby("symbol", sort=True):
        c = grp["close"].astype("float64")
        v = grp["volume"].astype("float64")
        n = len(v)
        v20 = v.tail(20)
        mean20 = float(v20.mean()) if n >= 20 else np.nan
        std20 = float(v20.std(ddof=1)) if n >= 20 else np.nan
        rel_vol = float(v.iloc[-1] / mean20) if n >= 20 and mean20 > 0 else np.nan

        buckets["I11"].append({"symbol": sym, "value": rel_vol})
        buckets["I12"].append({"symbol": sym, "value": float((v.iloc[-1] - mean20) / std20) if n >= 20 and std20 > 0 else np.nan})
        buckets["I13"].append({"symbol": sym, "value": float(v.tail(5).mean() / v.tail(15).mean() - 1.0) if n >= 15 and v.tail(15).mean() > 0 else np.nan})

        ret1 = float(c.iloc[-1] / c.iloc[-2] - 1.0) if n >= 2 and c.iloc[-2] > 0 else np.nan
        buckets["I14"].append({"symbol": sym, "value": float(np.sign(ret1) * rel_vol) if pd.notna(ret1) and pd.notna(rel_vol) else np.nan})

        if n >= 11:
            direction = np.sign(c.diff()).fillna(0.0)
            obv = (direction * v).cumsum()
            vol_sum = float(v.tail(10).sum())
            buckets["I15"].append({"symbol": sym, "value": float((obv.iloc[-1] - obv.iloc[-11]) / vol_sum) if vol_sum > 0 else np.nan})
        else:
            buckets["I15"].append({"symbol": sym, "value": np.nan})

        dvol = c * v
        buckets["I16"].append({"symbol": sym, "value": float(dvol.tail(5).mean() / dvol.tail(20).mean() - 1.0) if n >= 20 and dvol.tail(20).mean() > 0 else np.nan})

    results = {
        fid: IntradayFactorResult(
            factor_id=fid,
            status=IntradayCalcStatus.COMPUTED if any(pd.notna(r["value"]) for r in rows) else IntradayCalcStatus.INSUFFICIENT_HISTORY,
            data=build_intraday_frame(rows, as_of),
        )
        for fid, rows in buckets.items()
    }
    # I17–I20 require tick/trade-level data (never fabricated from OHLCV)
    for fid, reason in [
        ("I17", "Requires tick_trade_flow (aggressive buy/sell volume)."),
        ("I18", "Requires trade_count per bar."),
        ("I19", "Requires trade_count per bar."),
        ("I20", "Requires tick_trade_flow (signed trade volume)."),
    ]:
        results[fid] = make_intraday_na(fid, reason, symbols=syms, as_of=str(as_of))
    return results
