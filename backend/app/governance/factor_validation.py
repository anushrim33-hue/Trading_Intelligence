"""Track-aware batch factor validation runner with Benjamini-Hochberg FDR adjustment."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

from app.governance.schemas import TrackIdentity
from app.governance.statistical_tests import benjamini_hochberg_fdr


def validate_factor_batch(
    factor_df: pd.DataFrame,
    target_returns: pd.Series,
    *,
    track: TrackIdentity,
    factor_ids: list[str],
    min_samples: int = 10,
) -> pd.DataFrame:
    """Evaluate IC, Pearson correlation, missingness, and FDR q-values for each factor ID.

    Unavailable or insufficient-sample factors are explicitly labeled `NOT_AVAILABLE`.
    """
    y = pd.to_numeric(target_returns, errors="coerce")
    rows: list[dict] = []
    valid_pvals: list[float] = []
    valid_row_idxs: list[int] = []

    for fid in factor_ids:
        if fid not in factor_df.columns:
            rows.append(
                {
                    "track": track.value,
                    "factor_id": fid,
                    "status": "NOT_AVAILABLE",
                    "sample_count": 0,
                    "missing_pct": 100.0,
                    "spearman_ic": None,
                    "pearson_ic": None,
                    "p_value": None,
                    "fdr_q_value": None,
                }
            )
            continue

        x = pd.to_numeric(factor_df[fid], errors="coerce")
        missing_pct = round(float(x.isna().mean() * 100.0), 2) if len(x) > 0 else 100.0
        mask = x.notna() & y.notna()
        n = int(mask.sum())
        if n < min_samples or x.loc[mask].std() == 0 or y.loc[mask].std() == 0:
            rows.append(
                {
                    "track": track.value,
                    "factor_id": fid,
                    "status": "INSUFFICIENT_DATA",
                    "sample_count": n,
                    "missing_pct": missing_pct,
                    "spearman_ic": None,
                    "pearson_ic": None,
                    "p_value": None,
                    "fdr_q_value": None,
                }
            )
            continue

        sp_res = spearmanr(x.loc[mask], y.loc[mask])
        pr_res = pearsonr(x.loc[mask], y.loc[mask])
        pval = float(sp_res.pvalue) if np.isfinite(sp_res.pvalue) else 1.0
        valid_row_idxs.append(len(rows))
        valid_pvals.append(pval)
        rows.append(
            {
                "track": track.value,
                "factor_id": fid,
                "status": "EVALUATED",
                "sample_count": n,
                "missing_pct": missing_pct,
                "spearman_ic": round(float(sp_res.statistic), 6),
                "pearson_ic": round(float(pr_res.statistic), 6),
                "p_value": round(pval, 8),
                "fdr_q_value": None,
            }
        )

    if valid_pvals:
        q_vals = benjamini_hochberg_fdr(valid_pvals)
        for row_idx, qv in zip(valid_row_idxs, q_vals):
            rows[row_idx]["fdr_q_value"] = qv

    return pd.DataFrame(rows)
