"""Category 4: Intraday Market Microstructure (I29–I36, 15%).

L1/L2 quote & tick factors (I29–I33) strictly return NOT_AVAILABLE when absent.
OHLCV microstructure proxies (I34–I36) compute from completed bars only.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.base import build_intraday_frame, make_intraday_na, prepare_completed_bars
from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult


def compute_intraday_microstructure_factors(
    bars_df: pd.DataFrame,
    as_of: str | pd.Timestamp,
) -> dict[str, IntradayFactorResult]:
    df = prepare_completed_bars(bars_df, as_of=as_of)
    syms = sorted(df["symbol"].unique().tolist()) if not df.empty else []

    results: dict[str, IntradayFactorResult] = {
        "I29": make_intraday_na("I29", "Requires L1 quote data (bid, ask).", symbols=syms, as_of=str(as_of)),
        "I30": make_intraday_na("I30", "Requires L1 quote data (bid_qty, ask_qty).", symbols=syms, as_of=str(as_of)),
        "I31": make_intraday_na("I31", "Requires L2 order-book depth (5 levels).", symbols=syms, as_of=str(as_of)),
        "I32": make_intraday_na("I32", "Requires L1 quote data for microprice.", symbols=syms, as_of=str(as_of)),
        "I33": make_intraday_na("I33", "Requires tick_trade_flow for intraday Kyle's lambda.", symbols=syms, as_of=str(as_of)),
    }

    if df.empty:
        for fid in ("I34", "I35", "I36"):
            results[fid] = make_intraday_na(fid, "No completed bars.", as_of=str(as_of))
        return results

    i34, i35, i36 = [], [], []
    for sym, grp in df.groupby("symbol", sort=True):
        o = grp["open"].astype("float64")
        h = grp["high"].astype("float64")
        l = grp["low"].astype("float64")
        c = grp["close"].astype("float64")

        dp = c.diff().dropna()
        if len(dp) >= 20 and c.iloc[-1] > 0:
            cov = float(dp.tail(20).cov(dp.shift(1).tail(20)))
            roll = 2.0 * np.sqrt(max(0.0, -cov)) / float(c.iloc[-1])
            i34.append({"symbol": sym, "value": float(roll)})
        else:
            i34.append({"symbol": sym, "value": np.nan})

        rng_last = float(h.iloc[-1] - l.iloc[-1])
        i35.append({"symbol": sym, "value": float(((c.iloc[-1] - l.iloc[-1]) - (h.iloc[-1] - c.iloc[-1])) / rng_last) if rng_last > 0 else np.nan})

        if len(c) >= 5:
            rng5 = (h.tail(5) - l.tail(5)).replace(0.0, np.nan)
            eff = ((c.tail(5) - o.tail(5)).abs() / rng5).mean()
            i36.append({"symbol": sym, "value": float(eff) if pd.notna(eff) else np.nan})
        else:
            i36.append({"symbol": sym, "value": np.nan})

    for fid, rows in [("I34", i34), ("I35", i35), ("I36", i36)]:
        results[fid] = IntradayFactorResult(
            factor_id=fid,
            status=IntradayCalcStatus.COMPUTED if any(pd.notna(r["value"]) for r in rows) else IntradayCalcStatus.INSUFFICIENT_HISTORY,
            data=build_intraday_frame(rows, as_of),
        )
    return results
