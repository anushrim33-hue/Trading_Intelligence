"""Category F — Fundamental Value and Quality (Factors F02–F15, 25% weight)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.base import (
    build_output_frame,
    make_not_available_result,
    prepare_pit_daily_prices,
    prepare_pit_fundamentals,
    safe_divide,
)
from app.positional.factors.schemas import CalculationStatus, FactorResult
from app.shared.data.pit import resolve_pit_latest


def _latest_price_map(prices_df: pd.DataFrame | None, as_of: str | pd.Timestamp) -> pd.Series:
    if prices_df is None or prices_df.empty:
        return pd.Series(dtype="float64")
    pit_prices = prepare_pit_daily_prices(prices_df, as_of=as_of)
    if pit_prices.empty:
        return pd.Series(dtype="float64")
    return pit_prices.groupby("symbol")["close"].last().astype("float64")


def _extract_metric_series(pit_fund: pd.DataFrame, metric_name: str, as_of: str | pd.Timestamp) -> pd.Series:
    subset = pit_fund.loc[pit_fund["metric_name"] == metric_name]
    if subset.empty:
        return pd.Series(dtype="float64")
    latest = resolve_pit_latest(
        subset,
        as_of=as_of,
        entity_col="symbol",
        metric_col="metric_name",
        event_date_col="event_date" if "event_date" in subset.columns else "available_at",
        availability_col="available_at",
    )
    if latest.empty:
        return pd.Series(dtype="float64")
    return pd.Series(
        pd.to_numeric(latest["metric_value"], errors="coerce").values,
        index=latest["symbol"].astype(str).str.strip().str.upper(),
        dtype="float64",
    )


def _ratio_result(
    factor_id: str,
    numerator: pd.Series,
    denominator: pd.Series,
    observation_date: str | pd.Timestamp,
) -> FactorResult:
    symbols = sorted(set(numerator.index) | set(denominator.index))
    if not symbols:
        return make_not_available_result(
            factor_id,
            "No point-in-time fundamental records available for required metrics.",
            observation_date=str(observation_date),
        )
    num_aligned = numerator.reindex(symbols)
    den_aligned = denominator.reindex(symbols)
    vals = safe_divide(num_aligned, den_aligned)
    # Denominator <= 0 yields NaN for valuation/ratio interpretability safety where appropriate
    rows = [{"symbol": s, "value": float(vals.loc[s]) if pd.notna(vals.loc[s]) else np.nan} for s in symbols]
    return FactorResult(
        factor_id=factor_id,
        status=CalculationStatus.COMPUTED,
        data=build_output_frame(rows, observation_date),
    )


def compute_fundamental_factors(
    fundamentals_df: pd.DataFrame | None,
    prices_df: pd.DataFrame | None,
    observation_date: str | pd.Timestamp,
) -> dict[str, FactorResult]:
    """Compute Factors F02–F15 strictly point-in-time (`available_at <= observation_date`)."""
    pit_fund = prepare_pit_fundamentals(fundamentals_df, as_of=observation_date)
    if pit_fund.empty:
        reason = "No point-in-time fundamental data available as of observation_date."
        return {
            f"F{num:02d}": make_not_available_result(
                f"F{num:02d}", reason, observation_date=str(observation_date)
            )
            for num in range(2, 16)
        }

    close = _latest_price_map(prices_df, as_of=observation_date)
    m = lambda name: _extract_metric_series(pit_fund, name, as_of=observation_date)

    ttm_ni = m("ttm_net_income")
    ttm_cfo = m("ttm_cfo")
    total_assets = m("total_assets")
    ttm_rev = m("ttm_revenue")
    ttm_rev_prev = m("ttm_revenue_prev_yr")

    # Accruals = (NI - CFO) / Total Assets
    accrual_num = ttm_ni.reindex(sorted(set(ttm_ni.index) | set(ttm_cfo.index))) - ttm_cfo.reindex(
        sorted(set(ttm_ni.index) | set(ttm_cfo.index))
    )
    # Revenue growth = (rev / rev_prev) - 1
    rev_idx = sorted(set(ttm_rev.index) | set(ttm_rev_prev.index))
    rev_growth = safe_divide(ttm_rev.reindex(rev_idx), ttm_rev_prev.reindex(rev_idx)) - 1.0

    return {
        "F02": _ratio_result("F02", m("ttm_eps"), close, observation_date),
        "F03": _ratio_result("F03", m("book_value_per_share"), close, observation_date),
        "F04": _ratio_result("F04", m("ttm_fcf"), m("market_cap"), observation_date),
        "F05": _ratio_result("F05", m("ttm_ebitda"), m("enterprise_value"), observation_date),
        "F06": _ratio_result("F06", ttm_rev, m("market_cap"), observation_date),
        "F07": _ratio_result("F07", ttm_ni, m("avg_equity"), observation_date),
        "F08": _ratio_result("F08", m("ttm_nopat"), m("invested_capital"), observation_date),
        "F09": _ratio_result("F09", m("ttm_gross_profit"), total_assets, observation_date),
        "F10": _ratio_result("F10", m("ttm_operating_income"), ttm_rev, observation_date),
        "F11": _ratio_result("F11", ttm_cfo, ttm_ni, observation_date),
        "F12": _ratio_result("F12", accrual_num, total_assets, observation_date),
        "F13": _ratio_result("F13", m("total_debt"), m("total_equity"), observation_date),
        "F14": _ratio_result("F14", m("ttm_ebit"), m("ttm_interest_expense"), observation_date),
        "F15": FactorResult(
            factor_id="F15",
            status=CalculationStatus.COMPUTED if rev_growth.notna().any() else CalculationStatus.NOT_AVAILABLE,
            data=build_output_frame(
                [{"symbol": s, "value": float(rev_growth.loc[s]) if pd.notna(rev_growth.loc[s]) else np.nan} for s in rev_idx],
                observation_date,
            ),
            reason=None if rev_growth.notna().any() else "Missing ttm_revenue or ttm_revenue_prev_yr.",
        ),
    }
