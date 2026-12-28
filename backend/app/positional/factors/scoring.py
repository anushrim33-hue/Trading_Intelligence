"""Weighted scoring engine for the positional 50-factor architecture.

Approved category formula:
    S = 0.25*F + 0.30*M + 0.20*L + 0.10*E + 0.15*G

Strict rules:
- Never silently renormalize weights when factors are missing.
- Zero-weight gate factors (F01, F46–F50) never enter the composite score.
- If weighted coverage < `min_coverage`, score is marked `BLOCKED_LOW_COVERAGE`.
- If any hard control gate fails, score status is `BLOCKED_HARD_GATE` regardless
  of how high the composite score would be.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.registry import DEFAULT_REGISTRY, FactorRegistry
from app.positional.factors.schemas import (
    CATEGORY_WEIGHTS,
    ControlGateResult,
    FactorCategory,
    GateOutcome,
    ScoreStatus,
)

SCORING_CATEGORIES: tuple[FactorCategory, ...] = (
    FactorCategory.FUNDAMENTAL,
    FactorCategory.MOMENTUM,
    FactorCategory.RISK_ACTIVITY,
    FactorCategory.EVENTS,
    FactorCategory.MACRO,
)


def compute_symbol_scores(
    normalized_factors: dict[str, pd.DataFrame],
    symbols: list[str],
    *,
    registry: FactorRegistry = DEFAULT_REGISTRY,
    gate_results_by_symbol: dict[str, list[ControlGateResult]] | None = None,
    min_coverage: float = 0.60,
) -> pd.DataFrame:
    """Compute category scores, composite score, coverage, and confidence per symbol.

    Each factor's contribution is `original_weight * normalized_z`.
    Category score `C_k` is `(sum of available contributions in category k) / W_k`
    (no silent renormalization across missing factors).
    Composite score `S` is `sum(W_k * C_k)` = exact sum of all available factor
    contributions `sum(w_i * z_i)`.
    """
    scoring_defs = registry.scoring_factors()
    total_possible_weight = sum(d.weight for d in scoring_defs)

    # Pre-index normalized z-scores per factor by symbol
    z_lookup: dict[str, dict[str, float]] = {}
    for fdef in scoring_defs:
        df = normalized_factors.get(fdef.factor_id)
        if df is None or df.empty or "normalized_z" not in df.columns:
            z_lookup[fdef.factor_id] = {}
            continue
        syms = df["symbol"].astype(str).str.strip().str.upper()
        zs = pd.to_numeric(df["normalized_z"], errors="coerce")
        z_lookup[fdef.factor_id] = {
            s: float(z) for s, z in zip(syms, zs) if pd.notna(z) and np.isfinite(z)
        }

    rows: list[dict[str, object]] = []
    for raw_sym in sorted({s.strip().upper() for s in symbols}):
        cat_contrib_sum: dict[FactorCategory, float] = {c: 0.0 for c in SCORING_CATEGORIES}
        cat_available_weight: dict[FactorCategory, float] = {c: 0.0 for c in SCORING_CATEGORIES}
        available_weight = 0.0
        missing_factors: list[str] = []

        for fdef in scoring_defs:
            z_val = z_lookup[fdef.factor_id].get(raw_sym)
            if z_val is None:
                missing_factors.append(fdef.factor_id)
                continue
            contrib = fdef.weight * z_val
            cat_contrib_sum[fdef.category] += contrib
            cat_available_weight[fdef.category] += fdef.weight
            available_weight += fdef.weight

        coverage_ratio = available_weight / total_possible_weight if total_possible_weight > 0 else 0.0
        coverage_pct = round(coverage_ratio * 100.0, 2)

        # Category scores expressed on the [-3, 3] scale using fixed category weight W_k
        # (NO silent renormalization over missing factors).
        category_scores: dict[str, float | None] = {}
        for cat in SCORING_CATEGORIES:
            w_k = CATEGORY_WEIGHTS[cat]
            if cat_available_weight[cat] == 0.0:
                category_scores[f"cat_{cat.value}"] = None
            else:
                category_scores[f"cat_{cat.value}"] = round(cat_contrib_sum[cat] / w_k, 6)

        composite_raw = sum(
            CATEGORY_WEIGHTS[cat] * (category_scores[f"cat_{cat.value}"] or 0.0)
            for cat in SCORING_CATEGORIES
        )

        # Evaluate hard control gates (veto rule)
        gates = (gate_results_by_symbol or {}).get(raw_sym, [])
        failed_hard_gates = [
            g.gate_id for g in gates if g.is_hard_gate and g.outcome == GateOutcome.FAIL
        ]
        hard_gate_passed = len(failed_hard_gates) == 0

        if not hard_gate_passed:
            status = ScoreStatus.BLOCKED_HARD_GATE
            composite_score: float | None = None
        elif coverage_ratio < min_coverage:
            status = ScoreStatus.BLOCKED_LOW_COVERAGE
            composite_score = None
        elif missing_factors:
            status = ScoreStatus.PARTIAL
            composite_score = round(composite_raw, 6)
        else:
            status = ScoreStatus.COMPLETE
            composite_score = round(composite_raw, 6)

        rows.append(
            {
                "symbol": raw_sym,
                "composite_score": composite_score,
                "raw_composite_unblocked": round(composite_raw, 6) if available_weight > 0 else None,
                **category_scores,
                "available_weight": round(available_weight, 6),
                "coverage_pct": coverage_pct,
                "missing_count": len(missing_factors),
                "missing_factors": missing_factors,
                "hard_gate_passed": hard_gate_passed,
                "failed_hard_gates": failed_hard_gates,
                "score_status": status.value,
            }
        )

    return pd.DataFrame(rows)
