"""Category 7: Intraday Market Regime Intelligence (I47–I50, 5%)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.base import build_intraday_frame, make_intraday_na, prepare_completed_bars
from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult


def compute_intraday_regime_factors(
    bars_df: pd.DataFrame,
    as_of: str | pd.Timestamp,
    *,
    index_bars_df: pd.DataFrame | None = None,
) -> dict[str, IntradayFactorResult]:
    df = prepare_completed_bars(bars_df, as_of=as_of)
    if df.empty:
        return {f"I{n:02d}": make_intraday_na(f"I{n:02d}", "No completed bars.", as_of=str(as_of)) for n in range(47, 51)}

    syms = sorted(df["symbol"].unique().tolist())
    ret15: dict[str, float] = {}
    i47_rows = []
    for sym, grp in df.groupby("symbol", sort=True):
        c = grp["close"].astype("float64")
        ret15[sym] = float(c.iloc[-1] / c.iloc[-16] - 1.0) if len(c) >= 16 and c.iloc[-16] > 0 else np.nan
        if len(c) >= 16:
            net_move = abs(float(c.iloc[-1] - c.iloc[-16]))
            path = float(c.diff().abs().tail(15).sum())
            i47_rows.append({"symbol": sym, "value": float(net_move / path) if path > 0 else np.nan})
        else:
            i47_rows.append({"symbol": sym, "value": np.nan})

    valid_r15 = [v for v in ret15.values() if pd.notna(v)]
    dispersion = float(np.std(valid_r15, ddof=1)) if len(valid_r15) >= 2 else np.nan

    idx_r15, idx_vol_pct = np.nan, np.nan
    if index_bars_df is not None and not index_bars_df.empty:
        idf = prepare_completed_bars(index_bars_df, as_of=as_of)
        if not idf.empty:
            ic = idf["close"].astype("float64")
            idx_r15 = float(ic.iloc[-1] / ic.iloc[-16] - 1.0) if len(ic) >= 16 and ic.iloc[-16] > 0 else np.nan
            irets = ic.pct_change().dropna()
            if len(irets) >= 20:
                rvol = irets.rolling(15).std().dropna()
                if not rvol.empty:
                    idx_vol_pct = float((rvol <= rvol.iloc[-1]).mean())

    i50_rows = [
        {"symbol": s, "value": float(np.sign(ret15[s]) * np.sign(idx_r15)) if pd.notna(ret15[s]) and pd.notna(idx_r15) else np.nan}
        for s in syms
    ]
    return {
        "I47": IntradayFactorResult(factor_id="I47", status=IntradayCalcStatus.COMPUTED if any(pd.notna(r["value"]) for r in i47_rows) else IntradayCalcStatus.INSUFFICIENT_HISTORY, data=build_intraday_frame(i47_rows, as_of)),
        "I48": IntradayFactorResult(factor_id="I48", status=IntradayCalcStatus.COMPUTED if pd.notna(dispersion) else IntradayCalcStatus.INSUFFICIENT_HISTORY, data=build_intraday_frame([{"symbol": s, "value": dispersion} for s in syms], as_of)),
        "I49": IntradayFactorResult(factor_id="I49", status=IntradayCalcStatus.COMPUTED if pd.notna(idx_vol_pct) else IntradayCalcStatus.NOT_AVAILABLE, data=build_intraday_frame([{"symbol": s, "value": idx_vol_pct} for s in syms], as_of)),
        "I50": IntradayFactorResult(factor_id="I50", status=IntradayCalcStatus.COMPUTED if any(pd.notna(r["value"]) for r in i50_rows) else IntradayCalcStatus.NOT_AVAILABLE, data=build_intraday_frame(i50_rows, as_of)),
    }
