"""Weighted intraday composite scoring engine (no silent weight redistribution)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.registry import DEFAULT_INTRADAY_REGISTRY, IntradayFactorRegistry
from app.intraday.alpha.schemas import INTRADAY_CATEGORY_WEIGHTS, IntradayFactorCategory


def compute_intraday_alpha_scores(
    normalized_factors: dict[str, pd.DataFrame],
    symbols: list[str],
    *,
    registry: IntradayFactorRegistry = DEFAULT_INTRADAY_REGISTRY,
    min_coverage: float = 0.50,
) -> pd.DataFrame:
    """Compute category scores, composite intraday alpha, coverage, and status."""
    z_lookup: dict[str, dict[str, float]] = {}
    for spec in registry.all():
        df = normalized_factors.get(spec.factor_id)
        if df is None or df.empty:
            z_lookup[spec.factor_id] = {}
            continue
        z_lookup[spec.factor_id] = {
            str(s).upper(): float(z)
            for s, z in zip(df["symbol"], pd.to_numeric(df["normalized_z"], errors="coerce"))
            if pd.notna(z) and np.isfinite(z)
        }

    rows = []
    for sym in sorted({s.strip().upper() for s in symbols}):
        cat_sum = {c: 0.0 for c in IntradayFactorCategory}
        cat_avail_w = {c: 0.0 for c in IntradayFactorCategory}
        avail_w = 0.0
        missing: list[str] = []

        for spec in registry.all():
            z = z_lookup[spec.factor_id].get(sym)
            if z is None:
                missing.append(spec.factor_id)
                continue
            cat_sum[spec.category] += spec.weight * z
            cat_avail_w[spec.category] += spec.weight
            avail_w += spec.weight

        cat_scores: dict[str, float | None] = {}
        for cat in IntradayFactorCategory:
            wk = INTRADAY_CATEGORY_WEIGHTS[cat]
            cat_scores[cat.value] = (
                round(cat_sum[cat] / wk, 6) if cat_avail_w[cat] > 0 else None
            )

        composite_raw = sum(
            INTRADAY_CATEGORY_WEIGHTS[cat] * (cat_scores[cat.value] or 0.0)
            for cat in IntradayFactorCategory
        )
        cov_pct = round(avail_w * 100.0, 2)
        if avail_w < min_coverage:
            status = "BLOCKED_LOW_COVERAGE"
            composite = None
        elif missing:
            status = "PARTIAL"
            composite = round(composite_raw, 6)
        else:
            status = "COMPLETE"
            composite = round(composite_raw, 6)

        rows.append(
            {
                "symbol": sym,
                "composite_alpha": composite,
                "raw_composite_unblocked": round(composite_raw, 6) if avail_w > 0 else None,
                "coverage_pct": cov_pct,
                "missing_factors": missing,
                "status": status,
                **{f"cat_{k}": v for k, v in cat_scores.items()},
            }
        )

    return pd.DataFrame(rows)
