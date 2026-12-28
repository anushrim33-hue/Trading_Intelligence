"""Category M — Price Trend and Momentum (Factors F16–F23, 30% weight)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.base import (
    build_output_frame,
    make_not_available_result,
    prepare_pit_daily_prices,
)
from app.positional.factors.schemas import CalculationStatus, FactorResult


def _calc_momentum_from_history(
    df: pd.DataFrame,
    observation_date: str | pd.Timestamp,
    *,
    factor_id: str,
    min_len: int,
    value_fn,
) -> FactorResult:
    rows: list[dict[str, object]] = []
    any_valid = False
    for symbol, grp in df.groupby("symbol", sort=True):
        if len(grp) < min_len:
            rows.append({"symbol": symbol, "value": np.nan})
            continue
        val = value_fn(grp)
        if val is not None and np.isfinite(val):
            any_valid = True
            rows.append({"symbol": symbol, "value": float(val)})
        else:
            rows.append({"symbol": symbol, "value": np.nan})

    status = (
        CalculationStatus.COMPUTED
        if any_valid
        else CalculationStatus.INSUFFICIENT_HISTORY
    )
    return FactorResult(
        factor_id=factor_id,
        status=status,
        data=build_output_frame(rows, observation_date),
        reason=None if any_valid else f"Requires at least {min_len} daily observations.",
    )


def compute_momentum_factors(
    prices_df: pd.DataFrame,
    observation_date: str | pd.Timestamp,
    *,
    benchmark_df: pd.DataFrame | None = None,
    benchmark_name: str = "NIFTY_500_TRI",
) -> dict[str, FactorResult]:
    """Compute Factors F16–F23 strictly point-in-time from positional daily prices."""
    pit_prices = prepare_pit_daily_prices(prices_df, as_of=observation_date)
    if pit_prices.empty:
        return {
            f"F{num:02d}": make_not_available_result(
                f"F{num:02d}",
                "No point-in-time daily price data available.",
                observation_date=str(observation_date),
            )
            for num in range(16, 24)
        }

    # Compute benchmark 63d return if provided
    bench_ret_63: float | None = None
    if benchmark_df is not None and not benchmark_df.empty:
        bdf = benchmark_df.copy()
        if "index_name" in bdf.columns:
            bdf = bdf.loc[bdf["index_name"].astype(str).str.upper() == benchmark_name.upper()]
        if "symbol" not in bdf.columns:
            bdf["symbol"] = benchmark_name
        pit_bench = prepare_pit_daily_prices(bdf, as_of=observation_date)
        if len(pit_bench) >= 64:
            c_end = float(pit_bench["close"].iloc[-1])
            c_start = float(pit_bench["close"].iloc[-64])
            if c_start > 0:
                bench_ret_63 = (c_end / c_start) - 1.0

    results = {
        "F16": _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F16", min_len=253,
            value_fn=lambda g: (g["close"].iloc[-22] / g["close"].iloc[-253]) - 1.0
            if g["close"].iloc[-253] > 0 else np.nan,
        ),
        "F17": _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F17", min_len=127,
            value_fn=lambda g: (g["close"].iloc[-22] / g["close"].iloc[-127]) - 1.0
            if g["close"].iloc[-127] > 0 else np.nan,
        ),
        "F18": _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F18", min_len=64,
            value_fn=lambda g: (g["close"].iloc[-1] / g["close"].iloc[-64]) - 1.0
            if g["close"].iloc[-64] > 0 else np.nan,
        ),
        "F19": _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F19", min_len=22,
            value_fn=lambda g: (g["close"].iloc[-1] / g["close"].iloc[-22]) - 1.0
            if g["close"].iloc[-22] > 0 else np.nan,
        ),
        "F20": _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F20", min_len=50,
            value_fn=lambda g: (g["close"].iloc[-1] / g["close"].tail(50).mean()) - 1.0
            if g["close"].tail(50).mean() > 0 else np.nan,
        ),
        "F21": _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F21", min_len=200,
            value_fn=lambda g: (g["close"].iloc[-1] / g["close"].tail(200).mean()) - 1.0
            if g["close"].tail(200).mean() > 0 else np.nan,
        ),
        "F22": _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F22", min_len=252,
            value_fn=lambda g: g["close"].iloc[-1] / g["high"].tail(252).max()
            if "high" in g.columns and g["high"].tail(252).max() > 0 else np.nan,
        ),
    }

    if bench_ret_63 is None:
        results["F23"] = make_not_available_result(
            "F23",
            f"Benchmark '{benchmark_name}' lacks 64 point-in-time observations for 63d relative return.",
            symbols=sorted(pit_prices["symbol"].unique().tolist()),
            observation_date=str(observation_date),
        )
    else:
        results["F23"] = _calc_momentum_from_history(
            pit_prices, observation_date, factor_id="F23", min_len=64,
            value_fn=lambda g: ((g["close"].iloc[-1] / g["close"].iloc[-64]) - 1.0) - bench_ret_63
            if g["close"].iloc[-64] > 0 else np.nan,
        )

    return results
