"""Point-in-time factor interaction, nonlinear Spearman correlation, and redundancy analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.patterns.schemas import FactorInteractionReport


def analyze_factor_interactions(
    factor_matrix: pd.DataFrame,
    *,
    track: str,
    as_of: str,
    redundancy_threshold: float = 0.85,
    min_periods: int = 10,
) -> FactorInteractionReport:
    """Compute pairwise Pearson & Spearman correlations and flag redundant factor pairs."""
    numeric = factor_matrix.apply(pd.to_numeric, errors="coerce")
    pearson = numeric.corr(method="pearson", min_periods=min_periods)
    spearman = numeric.corr(method="spearman", min_periods=min_periods)

    cols = list(numeric.columns)
    redundant: list[dict] = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            c1, c2 = cols[i], cols[j]
            p_val = pearson.loc[c1, c2]
            s_val = spearman.loc[c1, c2]
            if (pd.notna(p_val) and abs(float(p_val)) >= redundancy_threshold) or (
                pd.notna(s_val) and abs(float(s_val)) >= redundancy_threshold
            ):
                redundant.append(
                    {
                        "factor_a": c1,
                        "factor_b": c2,
                        "pearson": round(float(p_val), 4) if pd.notna(p_val) else None,
                        "spearman": round(float(s_val), 4) if pd.notna(s_val) else None,
                    }
                )

    def _to_dict(mat: pd.DataFrame) -> dict[str, dict[str, float | None]]:
        return {
            r: {c: round(float(mat.loc[r, c]), 4) if pd.notna(mat.loc[r, c]) else None for c in cols}
            for r in cols
        }

    return FactorInteractionReport(
        track=track,
        as_of=as_of,
        pairwise_pearson=_to_dict(pearson),
        pairwise_spearman=_to_dict(spearman),
        redundant_pairs=redundant,
        sample_size=int(len(numeric)),
    )
