"""Category 5: Intraday Relative Strength & Sector Intelligence (I37–I42, 10%)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.base import build_intraday_frame, make_intraday_na, prepare_completed_bars
from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult


def compute_intraday_relative_strength_factors(
    bars_df: pd.DataFrame,
    as_of: str | pd.Timestamp,
    *,
    index_bars_df: pd.DataFrame | None = None,
    sector_map: dict[str, str] | None = None,
) -> dict[str, IntradayFactorResult]:
    df = prepare_completed_bars(bars_df, as_of=as_of)
    if df.empty:
        return {f"I{n:02d}": make_intraday_na(f"I{n:02d}", "No completed bars.", as_of=str(as_of)) for n in range(37, 43)}

    syms = sorted(df["symbol"].unique().tolist())
    ret5: dict[str, float] = {}
    ret15: dict[str, float] = {}
    above_vwap: list[bool] = []
    for sym, grp in df.groupby("symbol", sort=True):
        c = grp["close"].astype("float64")
        ret5[sym] = float(c.iloc[-1] / c.iloc[-6] - 1.0) if len(c) >= 6 and c.iloc[-6] > 0 else np.nan
        ret15[sym] = float(c.iloc[-1] / c.iloc[-16] - 1.0) if len(c) >= 16 and c.iloc[-16] > 0 else np.nan
        if {"high", "low", "volume"}.issubset(grp.columns) and grp["volume"].sum() > 0:
            tp = (grp["high"] + grp["low"] + c) / 3.0
            vwap = float((tp * grp["volume"]).sum() / grp["volume"].sum())
            above_vwap.append(bool(c.iloc[-1] > vwap))

    idx_r5, idx_r15 = np.nan, np.nan
    if index_bars_df is not None and not index_bars_df.empty:
        idx_df = prepare_completed_bars(index_bars_df, as_of=as_of)
        if not idx_df.empty:
            ic = idx_df["close"].astype("float64")
            idx_r5 = float(ic.iloc[-1] / ic.iloc[-6] - 1.0) if len(ic) >= 6 and ic.iloc[-6] > 0 else np.nan
            idx_r15 = float(ic.iloc[-1] / ic.iloc[-16] - 1.0) if len(ic) >= 16 and ic.iloc[-16] > 0 else np.nan

    breadth = float(sum(above_vwap) / len(above_vwap)) if above_vwap else np.nan
    r15_s = pd.Series(ret15, dtype="float64")
    pct_ranks = r15_s.rank(pct=True)

    sec_mom: dict[str, float] = {}
    if sector_map:
        sec_vals: dict[str, list[float]] = {}
        for s, val in ret15.items():
            if pd.notna(val):
                sec = sector_map.get(s, "UNKNOWN").upper()
                sec_vals.setdefault(sec, []).append(val)
        sec_mom = {sec: float(np.mean(vs)) for sec, vs in sec_vals.items() if vs}

    def _pack(fid: str, mapping: dict[str, float]) -> IntradayFactorResult:
        rows = [{"symbol": s, "value": mapping.get(s, np.nan)} for s in syms]
        st = IntradayCalcStatus.COMPUTED if any(pd.notna(r["value"]) for r in rows) else IntradayCalcStatus.NOT_AVAILABLE
        return IntradayFactorResult(factor_id=fid, status=st, data=build_intraday_frame(rows, as_of))

    return {
        "I37": _pack("I37", {s: ret5[s] - idx_r5 if pd.notna(ret5[s]) and pd.notna(idx_r5) else np.nan for s in syms}),
        "I38": _pack("I38", {s: ret15[s] - idx_r15 if pd.notna(ret15[s]) and pd.notna(idx_r15) else np.nan for s in syms}),
        "I39": _pack("I39", {s: sec_mom.get(sector_map.get(s, "UNKNOWN").upper(), np.nan) if sector_map else np.nan for s in syms}),
        "I40": _pack("I40", {s: (ret15[s] - sec_mom.get(sector_map.get(s, "UNKNOWN").upper(), np.nan)) if sector_map and pd.notna(ret15[s]) else np.nan for s in syms}),
        "I41": _pack("I41", {s: breadth for s in syms}),
        "I42": _pack("I42", {s: float(pct_ranks.get(s, np.nan)) for s in syms}),
    }
