"""Category G — Macro Regime and Market Opportunity (Factors F41–F45, 15% weight)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.base import (
    build_output_frame,
    make_not_available_result,
    prepare_pit_daily_prices,
)
from app.positional.factors.schemas import CalculationStatus, FactorResult
from app.shared.data.pit import filter_as_of


def _broadcast_scalar(
    factor_id: str,
    value: float | None,
    symbols: list[str],
    observation_date: str | pd.Timestamp,
    missing_reason: str,
) -> FactorResult:
    if value is None or not np.isfinite(value):
        return make_not_available_result(
            factor_id, missing_reason, symbols=symbols, observation_date=str(observation_date)
        )
    rows = [{"symbol": s, "value": float(value)} for s in symbols]
    return FactorResult(
        factor_id=factor_id,
        status=CalculationStatus.COMPUTED,
        data=build_output_frame(rows, observation_date),
    )


def compute_macro_factors(
    observation_date: str | pd.Timestamp,
    *,
    symbols: list[str],
    macro_vix_df: pd.DataFrame | None = None,
    benchmark_df: pd.DataFrame | None = None,
    credit_spreads_df: pd.DataFrame | None = None,
    prices_df: pd.DataFrame | None = None,
) -> dict[str, FactorResult]:
    """Compute Factors F41–F45 strictly point-in-time."""
    sym_list = sorted({s.strip().upper() for s in symbols})

    # F41 & F42: India VIX Level & 252d Percentile Rank
    vix_level: float | None = None
    vix_pct: float | None = None
    if macro_vix_df is not None and not macro_vix_df.empty and {"series_name", "value"}.issubset(macro_vix_df.columns):
        pit_vix = filter_as_of(macro_vix_df, as_of=observation_date) if "available_at" in macro_vix_df.columns else macro_vix_df.copy()
        vix = pit_vix.loc[pit_vix["series_name"].astype(str).str.upper().str.contains("VIX")]
        if not vix.empty:
            vals = pd.to_numeric(vix["value"], errors="coerce").dropna()
            if not vals.empty:
                vix_level = float(vals.iloc[-1])
                if len(vals) >= 20:
                    window = vals.tail(252)
                    vix_pct = float((window <= vix_level).mean())

    # F43: Benchmark Trend Regime (Nifty 50 50/200 SMA)
    bench_trend: float | None = None
    if benchmark_df is not None and not benchmark_df.empty:
        bdf = benchmark_df.copy()
        if "index_name" in bdf.columns:
            bdf = bdf.loc[bdf["index_name"].astype(str).str.upper().isin({"NIFTY_50", "NIFTY50"})]
        if "symbol" not in bdf.columns:
            bdf["symbol"] = "NIFTY_50"
        pit_b = prepare_pit_daily_prices(bdf, as_of=observation_date)
        if len(pit_b) >= 200:
            sma50 = float(pit_b["close"].tail(50).mean())
            sma200 = float(pit_b["close"].tail(200).mean())
            if sma200 > 0:
                bench_trend = (sma50 / sma200) - 1.0

    # F44: Credit Spread Regime (specialist)
    credit_spread: float | None = None
    if credit_spreads_df is not None and not credit_spreads_df.empty and "credit_spread_bps" in credit_spreads_df.columns:
        pit_cs = filter_as_of(credit_spreads_df, as_of=observation_date) if "available_at" in credit_spreads_df.columns else credit_spreads_df.copy()
        if not pit_cs.empty:
            vals = pd.to_numeric(pit_cs["credit_spread_bps"], errors="coerce").dropna()
            if not vals.empty:
                credit_spread = float(vals.iloc[-1])

    # F45: Market Breadth (% of universe stocks above 50d SMA)
    breadth: float | None = None
    if prices_df is not None and not prices_df.empty:
        pit_p = prepare_pit_daily_prices(prices_df, as_of=observation_date)
        above_flags: list[bool] = []
        for _, grp in pit_p.groupby("symbol"):
            if len(grp) >= 50:
                sma50 = grp["close"].tail(50).mean()
                if sma50 > 0:
                    above_flags.append(bool(grp["close"].iloc[-1] > sma50))
        if above_flags:
            breadth = float(sum(above_flags) / len(above_flags))

    return {
        "F41": _broadcast_scalar(
            "F41", vix_level, sym_list, observation_date,
            "Macro dataset 'macro_vix' (INDIA_VIX) not available.",
        ),
        "F42": _broadcast_scalar(
            "F42", vix_pct, sym_list, observation_date,
            "Insufficient point-in-time India VIX history (min 20 observations).",
        ),
        "F43": _broadcast_scalar(
            "F43", bench_trend, sym_list, observation_date,
            "Nifty 50 benchmark lacks 200 point-in-time observations for 50/200 SMA regime.",
        ),
        "F44": _broadcast_scalar(
            "F44", credit_spread, sym_list, observation_date,
            "Specialist dataset 'specialist_credit_spreads' not available.",
        ),
        "F45": _broadcast_scalar(
            "F45", breadth, sym_list, observation_date,
            "Insufficient daily price history (min 50d) for market breadth calculation.",
        ),
    }
