"""Category 1: Intraday Price Momentum & Trend (I01–I10, 25%)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.base import build_intraday_frame, make_intraday_na, prepare_completed_bars
from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult


def compute_intraday_momentum_factors(
    bars_df: pd.DataFrame,
    as_of: str | pd.Timestamp,
    *,
    opening_range_bars: int = 3,
) -> dict[str, IntradayFactorResult]:
    df = prepare_completed_bars(bars_df, as_of=as_of)
    if df.empty:
        return {f"I{n:02d}": make_intraday_na(f"I{n:02d}", "No completed bars.", as_of=str(as_of)) for n in range(1, 11)}

    buckets: dict[str, list[dict[str, object]]] = {f"I{n:02d}": [] for n in range(1, 11)}
    for sym, grp in df.groupby("symbol", sort=True):
        c = grp["close"].astype("float64")
        h = grp["high"].astype("float64") if "high" in grp.columns else c
        l = grp["low"].astype("float64") if "low" in grp.columns else c
        v = grp["volume"].astype("float64") if "volume" in grp.columns else pd.Series(np.nan, index=c.index)
        n = len(c)

        buckets["I01"].append({"symbol": sym, "value": float(c.iloc[-1] / c.iloc[-6] - 1.0) if n >= 6 and c.iloc[-6] > 0 else np.nan})
        buckets["I02"].append({"symbol": sym, "value": float(c.iloc[-1] / c.iloc[-16] - 1.0) if n >= 16 and c.iloc[-16] > 0 else np.nan})
        buckets["I03"].append({"symbol": sym, "value": float(c.iloc[-1] / c.iloc[-31] - 1.0) if n >= 31 and c.iloc[-31] > 0 else np.nan})

        # Session-scoped slice for VWAP, VWAP reclaim, ORB, and session high
        if "trading_date" in grp.columns and grp["trading_date"].notna().any():
            latest_date = grp["trading_date"].iloc[-1]
            sess = grp.loc[grp["trading_date"] == latest_date]
        else:
            sess = grp
        sc = sess["close"].astype("float64")
        sh = sess["high"].astype("float64") if "high" in sess.columns else sc
        sl = sess["low"].astype("float64") if "low" in sess.columns else sc
        sv = sess["volume"].astype("float64") if "volume" in sess.columns else pd.Series(np.nan, index=sc.index)
        sn = len(sc)

        # Session VWAP
        tp = (sh + sl + sc) / 3.0
        v_sum = float(sv.sum())
        vwap_series = (tp * sv).cumsum() / sv.cumsum().replace(0.0, np.nan)
        vwap_last = float(vwap_series.iloc[-1]) if v_sum > 0 and pd.notna(vwap_series.iloc[-1]) else np.nan
        buckets["I04"].append({"symbol": sym, "value": float((sc.iloc[-1] - vwap_last) / vwap_last) if pd.notna(vwap_last) and vwap_last > 0 else np.nan})

        reclaim = np.nan
        if sn >= 4 and vwap_series.tail(4).notna().all():
            below_before = bool((sc.iloc[-4:-1] < vwap_series.iloc[-4:-1]).any())
            above_now = bool(sc.iloc[-1] > vwap_series.iloc[-1])
            reclaim = 1.0 if (below_before and above_now) else 0.0
        buckets["I05"].append({"symbol": sym, "value": reclaim})

        if sn > opening_range_bars:
            or_h = float(sh.iloc[:opening_range_bars].max())
            or_l = float(sl.iloc[:opening_range_bars].min())
            or_r = or_h - or_l
            buckets["I06"].append({"symbol": sym, "value": float((sc.iloc[-1] - or_h) / or_r) if or_r > 0 else np.nan})
        else:
            buckets["I06"].append({"symbol": sym, "value": np.nan})

        rets = c.pct_change().dropna()
        buckets["I07"].append({"symbol": sym, "value": float((rets.tail(10) > 0).mean()) if len(rets) >= 10 else np.nan})

        if n >= 16 and c.iloc[-6] > 0 and c.iloc[-16] > 0:
            r5 = (c.iloc[-1] / c.iloc[-6]) - 1.0
            r10_prev = (c.iloc[-6] / c.iloc[-16]) - 1.0
            buckets["I08"].append({"symbol": sym, "value": float(r5 - r10_prev)})
        else:
            buckets["I08"].append({"symbol": sym, "value": np.nan})

        if n >= 21:
            e9 = float(c.ewm(span=9, adjust=False).mean().iloc[-1])
            e21 = float(c.ewm(span=21, adjust=False).mean().iloc[-1])
            buckets["I09"].append({"symbol": sym, "value": float((e9 - e21) / e21) if e21 > 0 else np.nan})
        else:
            buckets["I09"].append({"symbol": sym, "value": np.nan})

        s_high = float(sh.max())
        buckets["I10"].append({"symbol": sym, "value": float(sc.iloc[-1] / s_high) if s_high > 0 else np.nan})

    return {
        fid: IntradayFactorResult(
            factor_id=fid,
            status=IntradayCalcStatus.COMPUTED if any(pd.notna(r["value"]) for r in rows) else IntradayCalcStatus.INSUFFICIENT_HISTORY,
            data=build_intraday_frame(rows, as_of),
        )
        for fid, rows in buckets.items()
    }
