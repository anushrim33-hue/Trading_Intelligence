"""Batch empirical validation runner for Phase 8 pattern detectors."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

from app.governance.schemas import TrackIdentity
from app.governance.statistical_tests import benjamini_hochberg_fdr, block_bootstrap_mean_ci


def validate_pattern_batch(
    pattern_flags: dict[str, pd.Series],
    forward_returns: pd.Series,
    *,
    track: TrackIdentity,
    min_occurrences: int = 10,
    is_real_oos: bool = False,
) -> pd.DataFrame:
    """Evaluate conditional forward returns, CI, t-test p-value, and FDR q-values.

    Pattern detection flags must be computed WITHOUT using `forward_returns`.
    """
    fwd = pd.to_numeric(forward_returns, errors="coerce")
    rows: list[dict] = []
    valid_pvals: list[float] = []
    valid_idxs: list[int] = []

    for pid, flag_s in pattern_flags.items():
        mask = flag_s.astype(bool) & fwd.notna()
        cond = fwd.loc[mask].to_numpy(dtype="float64")
        count = int(len(cond))
        if count < min_occurrences or np.std(cond, ddof=1) == 0:
            rows.append(
                {
                    "track": track.value,
                    "pattern_id": pid,
                    "status": "INSUFFICIENT_OCCURRENCES",
                    "occurrence_count": count,
                    "mean_forward_return": float(np.mean(cond)) if count > 0 else None,
                    "ci_95": None,
                    "p_value": None,
                    "fdr_q_value": None,
                    "oos_validated": False,
                }
            )
            continue

        t_res = ttest_1samp(cond, popmean=0.0)
        pval = float(t_res.pvalue) if np.isfinite(t_res.pvalue) else 1.0
        ci = block_bootstrap_mean_ci(cond, block_size=min(3, max(1, count // 4)), n_bootstrap=200)
        valid_idxs.append(len(rows))
        valid_pvals.append(pval)
        rows.append(
            {
                "track": track.value,
                "pattern_id": pid,
                "status": "EVALUATED",
                "occurrence_count": count,
                "mean_forward_return": round(float(np.mean(cond)), 6),
                "ci_95": ci,
                "p_value": round(pval, 8),
                "fdr_q_value": None,
                "oos_validated": is_real_oos,
            }
        )

    if valid_pvals:
        qvals = benjamini_hochberg_fdr(valid_pvals)
        for idx, qv in zip(valid_idxs, qvals):
            rows[idx]["fdr_q_value"] = qv

    return pd.DataFrame(rows)
