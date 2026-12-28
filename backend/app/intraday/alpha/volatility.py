"""Category 3: Intraday Volatility & Risk (I21–I28, 15%)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.base import build_intraday_frame, make_intraday_na, prepare_completed_bars
from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult


def compute_intraday_volatility_factors(
    bars_df: pd.DataFrame,
    as_of: str | pd.Timestamp,
) -> dict[str, IntradayFactorResult]:
    df = prepare_completed_bars(bars_df, as_of=as_of)
    if df.empty:
        return {f"I{n:02d}": make_intraday_na(f"I{n:02d}", "No completed bars.", as_of=str(as_of)) for n in range(21, 29)}

    buckets: dict[str, list[dict[str, object]]] = {f"I{n:02d}": [] for n in range(21, 29)}
    for sym, grp in df.groupby("symbol", sort=True):
        o = grp["open"].astype("float64")
        h = grp["high"].astype("float64")
        l = grp["low"].astype("float64")
        c = grp["close"].astype("float64")
        rets = c.pct_change().dropna()
        n = len(c)

        buckets["I21"].append({"symbol": sym, "value": float(rets.tail(15).std(ddof=1)) if len(rets) >= 15 else np.nan})

        prev_c = c.shift(1)
        tr = pd.concat([(h - l), (h - prev_c).abs(), (l - prev_c).abs()], axis=1).max(axis=1)
        buckets["I22"].append({"symbol": sym, "value": float(tr.tail(14).mean() / c.iloc[-1]) if n >= 14 and c.iloc[-1] > 0 else np.nan})

        rng = h - l
        buckets["I23"].append({"symbol": sym, "value": float(rng.iloc[-1] / rng.tail(15).mean()) if n >= 15 and rng.tail(15).mean() > 0 else np.nan})

        neg15 = rets.tail(15)
        neg15 = neg15[neg15 < 0]
        buckets["I24"].append({"symbol": sym, "value": float(neg15.std(ddof=1)) if len(neg15) >= 2 else np.nan})

        if n >= 10 and (o.tail(10) > 0).all() and (l.tail(10) > 0).all():
            gk = 0.5 * (np.log(h.tail(10) / l.tail(10)) ** 2) - (2.0 * np.log(2.0) - 1.0) * (np.log(c.tail(10) / o.tail(10)) ** 2)
            gk_mean = float(gk.mean())
            buckets["I25"].append({"symbol": sym, "value": float(np.sqrt(max(0.0, gk_mean)))})
        else:
            buckets["I25"].append({"symbol": sym, "value": np.nan})

        s_high = float(h.max())
        buckets["I26"].append({"symbol": sym, "value": float((c.iloc[-1] - s_high) / s_high) if s_high > 0 else np.nan})

        if len(rets) >= 15 and rets.tail(15).std(ddof=1) > 0:
            r15 = rets.tail(15)
            buckets["I27"].append({"symbol": sym, "value": float(r15.abs().max() / r15.std(ddof=1))})
        else:
            buckets["I27"].append({"symbol": sym, "value": np.nan})

        if len(rets) >= 20 and rets.tail(20).std(ddof=1) > 0:
            buckets["I28"].append({"symbol": sym, "value": float(rets.tail(5).std(ddof=1) / rets.tail(20).std(ddof=1))})
        else:
            buckets["I28"].append({"symbol": sym, "value": np.nan})

    return {
        fid: IntradayFactorResult(
            factor_id=fid,
            status=IntradayCalcStatus.COMPUTED if any(pd.notna(r["value"]) for r in rows) else IntradayCalcStatus.INSUFFICIENT_HISTORY,
            data=build_intraday_frame(rows, as_of),
        )
        for fid, rows in buckets.items()
    }
