"""Category E — Earnings and Information Events (Factors F38–F40, 10% weight)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.base import build_output_frame, make_not_available_result
from app.positional.factors.schemas import CalculationStatus, FactorResult
from app.shared.data.pit import filter_as_of


def compute_event_factors(
    observation_date: str | pd.Timestamp,
    *,
    symbols: list[str] | None = None,
    earnings_df: pd.DataFrame | None = None,
    insider_df: pd.DataFrame | None = None,
    earnings_nlp_df: pd.DataFrame | None = None,
) -> dict[str, FactorResult]:
    """Compute Factors F38–F40 strictly point-in-time."""
    sym_list = [s.strip().upper() for s in (symbols or [])]

    # F38: Standardized Unexpected Earnings (SUE)
    if (
        earnings_df is None
        or earnings_df.empty
        or not {"symbol", "actual_eps", "consensus_eps", "surprise_std"}.issubset(earnings_df.columns)
    ):
        f38 = make_not_available_result(
            "F38",
            "Dataset 'earnings_events' (actual_eps, consensus_eps, surprise_std) not available.",
            symbols=sym_list,
            observation_date=str(observation_date),
        )
    else:
        pit_e = filter_as_of(earnings_df, as_of=observation_date) if "available_at" in earnings_df.columns else earnings_df.copy()
        rows = [
            {
                "symbol": s,
                "value": float((g["actual_eps"].iloc[-1] - g["consensus_eps"].iloc[-1]) / g["surprise_std"].iloc[-1])
                if g["surprise_std"].iloc[-1] > 0 else np.nan,
            }
            for s, g in pit_e.groupby("symbol")
        ]
        f38 = FactorResult(
            factor_id="F38",
            status=CalculationStatus.COMPUTED if rows else CalculationStatus.NOT_AVAILABLE,
            data=build_output_frame(rows, observation_date),
            reason=None if rows else "No point-in-time earnings events available.",
        )

    # F39: Insider Transaction Classification (specialist)
    if (
        insider_df is None
        or insider_df.empty
        or not {"symbol", "value", "market_cap"}.issubset(insider_df.columns)
    ):
        f39 = make_not_available_result(
            "F39",
            "Specialist dataset 'specialist_insider_transactions' not available.",
            symbols=sym_list,
            observation_date=str(observation_date),
        )
    else:
        pit_i = filter_as_of(insider_df, as_of=observation_date) if "available_at" in insider_df.columns else insider_df.copy()
        rows = [
            {
                "symbol": s,
                "value": float(g["value"].sum() / g["market_cap"].iloc[-1])
                if g["market_cap"].iloc[-1] > 0 else np.nan,
            }
            for s, g in pit_i.groupby("symbol")
        ]
        f39 = FactorResult(
            factor_id="F39",
            status=CalculationStatus.COMPUTED if rows else CalculationStatus.NOT_AVAILABLE,
            data=build_output_frame(rows, observation_date),
            reason=None if rows else "No point-in-time insider transactions available.",
        )

    # F40: Earnings-Call NLP Sentiment (specialist)
    if (
        earnings_nlp_df is None
        or earnings_nlp_df.empty
        or not {"symbol", "sentiment_score"}.issubset(earnings_nlp_df.columns)
    ):
        f40 = make_not_available_result(
            "F40",
            "Specialist dataset 'specialist_earnings_nlp' not available.",
            symbols=sym_list,
            observation_date=str(observation_date),
        )
    else:
        pit_n = filter_as_of(earnings_nlp_df, as_of=observation_date) if "available_at" in earnings_nlp_df.columns else earnings_nlp_df.copy()
        rows = [{"symbol": s, "value": float(g["sentiment_score"].iloc[-1])} for s, g in pit_n.groupby("symbol")]
        f40 = FactorResult(
            factor_id="F40",
            status=CalculationStatus.COMPUTED if rows else CalculationStatus.NOT_AVAILABLE,
            data=build_output_frame(rows, observation_date),
            reason=None if rows else "No point-in-time earnings NLP scores available.",
        )

    return {"F38": f38, "F39": f39, "F40": f40}
