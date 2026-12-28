"""Traceable factor explanation builder per symbol and observation date."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from app.positional.factors.registry import DEFAULT_REGISTRY, FactorRegistry
from app.positional.factors.schemas import (
    CalculationStatus,
    ControlGateResult,
    FORMULA_VERSION,
    FactorContributionRow,
    FactorResult,
    REGISTRY_VERSION,
    ScoreExplanation,
    ScoreStatus,
)
from app.shared.data.pit import ensure_utc_timestamp


def build_score_explanation(
    *,
    symbol: str,
    observation_date: str | pd.Timestamp,
    score_row: dict[str, Any],
    factor_results: dict[str, FactorResult],
    normalized_factors: dict[str, pd.DataFrame],
    gate_results: list[ControlGateResult],
    data_quality_status: str = "UNKNOWN",
    source_lineage: dict[str, Any] | None = None,
    registry: FactorRegistry = DEFAULT_REGISTRY,
) -> ScoreExplanation:
    """Build a complete, traceable explanation for one symbol's positional score."""
    sym = symbol.strip().upper()
    obs_utc = ensure_utc_timestamp(observation_date).isoformat()

    details: list[FactorContributionRow] = []
    for fdef in registry.all():
        f_res = factor_results.get(fdef.factor_id)
        norm_df = normalized_factors.get(fdef.factor_id)

        raw_val: float | None = None
        if f_res is not None and not f_res.data.empty and "value" in f_res.data.columns:
            match = f_res.data.loc[f_res.data["symbol"].astype(str).str.upper() == sym, "value"]
            if not match.empty and pd.notna(match.iloc[0]) and np.isfinite(match.iloc[0]):
                raw_val = float(match.iloc[0])

        norm_z: float | None = None
        if norm_df is not None and not norm_df.empty and "normalized_z" in norm_df.columns:
            match = norm_df.loc[norm_df["symbol"].astype(str).str.upper() == sym, "normalized_z"]
            if not match.empty and pd.notna(match.iloc[0]) and np.isfinite(match.iloc[0]):
                norm_z = float(match.iloc[0])

        contrib: float | None = None
        if fdef.weight > 0.0 and norm_z is not None:
            contrib = round(fdef.weight * norm_z, 6)

        status = f_res.status if f_res is not None else CalculationStatus.NOT_AVAILABLE

        details.append(
            FactorContributionRow(
                factor_id=fdef.factor_id,
                factor_name=fdef.factor_name,
                category=fdef.category,
                raw_value=raw_val,
                normalized_z=round(norm_z, 6) if norm_z is not None else None,
                original_weight=fdef.weight,
                weighted_contribution=contrib,
                status=status,
                caveat=fdef.caveat,
            )
        )

    category_scores = {
        "F": score_row.get("cat_F"),
        "M": score_row.get("cat_M"),
        "L": score_row.get("cat_L"),
        "E": score_row.get("cat_E"),
        "G": score_row.get("cat_G"),
    }

    return ScoreExplanation(
        symbol=sym,
        observation_date=obs_utc,
        composite_score=score_row.get("composite_score"),
        category_scores=category_scores,
        coverage_pct=float(score_row.get("coverage_pct", 0.0)),
        score_status=ScoreStatus(score_row.get("score_status", ScoreStatus.BLOCKED_LOW_COVERAGE.value)),
        hard_gate_passed=bool(score_row.get("hard_gate_passed", True)),
        failed_gates=list(score_row.get("failed_hard_gates", [])),
        missing_factors=list(score_row.get("missing_factors", [])),
        factor_details=details,
        gate_results=gate_results,
        data_quality_status=data_quality_status,
        registry_version=REGISTRY_VERSION,
        formula_version=FORMULA_VERSION,
        source_lineage=source_lineage or {},
    )
