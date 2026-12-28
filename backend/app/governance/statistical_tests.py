"""Statistical validation tests: DSR, PBO, block bootstrap CI, and multiple-testing corrections."""

from __future__ import annotations

from itertools import combinations

import numpy as np
from scipy.stats import norm, rankdata


def compute_deflated_sharpe_ratio(
    returns: np.ndarray | list[float],
    *,
    num_trials: int = 1,
    benchmark_sharpe: float = 0.0,
) -> float | None:
    """Compute Deflated Sharpe Ratio (Bailey & Lopez de Prado style probability in [0, 1])."""
    r = np.asarray(returns, dtype="float64")
    r = r[np.isfinite(r)]
    n = len(r)
    if n < 10 or np.std(r, ddof=1) == 0:
        return None
    sr = float(np.mean(r) / np.std(r, ddof=1))
    # Skewness and excess kurtosis adjustment for Sharpe standard error
    m = np.mean(r)
    s = np.std(r, ddof=1)
    skew = float(np.mean(((r - m) / s) ** 3))
    kurt = float(np.mean(((r - m) / s) ** 4))

    var_term = max(1e-8, 1.0 - skew * sr + ((kurt - 1.0) / 4.0) * (sr ** 2))
    sr_se = float(np.sqrt(var_term / (n - 1)))

    # Expected maximum Sharpe across `num_trials` independent trials
    if num_trials > 1:
        euler = 0.5772156649
        z1 = norm.ppf(1.0 - 1.0 / num_trials)
        z2 = norm.ppf(1.0 - 1.0 / (num_trials * np.e))
        sr_star = benchmark_sharpe + sr_se * ((1.0 - euler) * z1 + euler * z2)
    else:
        sr_star = benchmark_sharpe

    z_score = (sr - sr_star) / sr_se
    return round(float(norm.cdf(z_score)), 6)


def estimate_pbo(
    in_sample_scores: np.ndarray | list[float],
    out_of_sample_scores: np.ndarray | list[float],
) -> float | None:
    """Simplified paired IS-winner-vs-OOS-median PBO approximation.

    For full Combinatorially Symmetric Cross-Validation (CSCV) over return
    matrices, use `compute_cscv_pbo()`.
    """
    is_arr = np.asarray(in_sample_scores, dtype="float64")
    oos_arr = np.asarray(out_of_sample_scores, dtype="float64")
    if is_arr.shape != oos_arr.shape or is_arr.size == 0:
        return None
    if is_arr.ndim == 1:
        is_arr = is_arr.reshape(1, -1)
        oos_arr = oos_arr.reshape(1, -1)
    if is_arr.shape[1] < 2:
        return None

    overfit_count = 0
    for row_idx in range(is_arr.shape[0]):
        best_is = int(np.argmax(is_arr[row_idx]))
        oos_row = oos_arr[row_idx]
        if oos_row[best_is] < np.median(oos_row):
            overfit_count += 1
    return round(float(overfit_count / is_arr.shape[0]), 6)


def compute_cscv_pbo(
    returns_matrix: np.ndarray,
    *,
    n_blocks: int = 6,
) -> dict[str, object]:
    """Compute Probability of Backtest Overfitting via Combinatorially Symmetric CV (CSCV).

    Args:
        returns_matrix: 2D array of shape `(n_observations, n_strategies)` with aligned
            chronological return series for all candidate strategies.
        n_blocks: Even integer `S >= 4` partitioning observations into `S` contiguous blocks.

    Returns:
        Dictionary containing `pbo` (`P(logit <= 0)`), `n_splits`, `mean_logit`,
        `n_strategies`, `n_blocks`, and `method = "CSCV"`.
    """
    mat = np.asarray(returns_matrix, dtype="float64")
    if mat.ndim != 2:
        raise ValueError("returns_matrix must be 2D with shape (n_observations, n_strategies).")
    n_obs, n_strats = mat.shape
    if n_strats < 2:
        raise ValueError("CSCV PBO requires at least 2 candidate strategies.")
    if n_blocks < 4 or n_blocks % 2 != 0:
        raise ValueError("n_blocks must be an even integer >= 4.")
    if np.any(~np.isfinite(mat)):
        raise ValueError("returns_matrix must not contain NaN or infinite values.")
    if n_obs < n_blocks * 2:
        raise ValueError(f"Need at least {n_blocks * 2} observations for {n_blocks} blocks.")

    # Partition into S contiguous chronological blocks
    usable = (n_obs // n_blocks) * n_blocks
    trimmed = mat[:usable]
    blocks = np.array_split(trimmed, n_blocks, axis=0)
    half = n_blocks // 2

    def _sharpe_vec(arr: np.ndarray) -> np.ndarray:
        stds = np.std(arr, axis=0, ddof=1)
        means = np.mean(arr, axis=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            sr = np.where(stds > 0, means / stds, -np.inf)
        return sr

    logits: list[float] = []
    for is_indices in combinations(range(n_blocks), half):
        is_set = set(is_indices)
        oos_indices = [i for i in range(n_blocks) if i not in is_set]
        is_arr = np.vstack([blocks[i] for i in is_indices])
        oos_arr = np.vstack([blocks[i] for i in oos_indices])

        is_sr = _sharpe_vec(is_arr)
        oos_sr = _sharpe_vec(oos_arr)
        best_is = int(np.argmax(is_sr))

        # Relative OOS rank mapped strictly inside (0, 1) to avoid log(0)
        ranks = rankdata(oos_sr, method="average")
        omega = float(np.clip(ranks[best_is] / (n_strats + 1.0), 1e-6, 1.0 - 1e-6))
        lam = float(np.log(omega / (1.0 - omega)))
        logits.append(lam)

    pbo = float(np.mean([1.0 if lam <= 0.0 else 0.0 for lam in logits]))
    return {
        "method": "CSCV",
        "pbo": round(pbo, 6),
        "n_splits": len(logits),
        "n_blocks": n_blocks,
        "n_strategies": n_strats,
        "mean_logit": round(float(np.mean(logits)), 6),
    }


def block_bootstrap_mean_ci(
    returns: np.ndarray | list[float],
    *,
    block_size: int = 5,
    n_bootstrap: int = 500,
    confidence: float = 0.95,
    random_state: int = 42,
) -> tuple[float, float] | None:
    """Compute moving-block bootstrap confidence interval for the mean return."""
    r = np.asarray(returns, dtype="float64")
    r = r[np.isfinite(r)]
    n = len(r)
    if n < max(block_size * 2, 10) or block_size < 1:
        return None

    rng = np.random.default_rng(random_state)
    n_blocks = int(np.ceil(n / block_size))
    max_start = n - block_size
    boot_means = np.empty(n_bootstrap, dtype="float64")

    for b in range(n_bootstrap):
        starts = rng.integers(0, max_start + 1, size=n_blocks)
        sample = np.concatenate([r[s : s + block_size] for s in starts])[:n]
        boot_means[b] = float(np.mean(sample))

    alpha = (1.0 - confidence) / 2.0
    lo = float(np.quantile(boot_means, alpha))
    hi = float(np.quantile(boot_means, 1.0 - alpha))
    return round(lo, 8), round(hi, 8)


def _validate_p_values(p_values: list[float]) -> list[float]:
    cleaned: list[float] = []
    for p in p_values:
        val = float(p)
        if not np.isfinite(val) or val < 0.0 or val > 1.0:
            raise ValueError(f"Invalid p-value {p}; must be finite and in [0, 1].")
        cleaned.append(val)
    return cleaned


def bonferroni_adjust(p_values: list[float]) -> list[float]:
    """Bonferroni family-wise error rate correction clipped to [0, 1]."""
    cleaned = _validate_p_values(p_values)
    m = len(cleaned)
    if m == 0:
        return []
    return [round(min(1.0, p * m), 8) for p in cleaned]


def benjamini_hochberg_fdr(p_values: list[float]) -> list[float]:
    """Benjamini-Hochberg false discovery rate adjusted q-values."""
    cleaned = _validate_p_values(p_values)
    m = len(cleaned)
    if m == 0:
        return []
    arr = np.asarray(cleaned, dtype="float64")
    order = np.argsort(arr)
    ranked = arr[order]
    q = np.empty(m, dtype="float64")
    running_min = 1.0
    for i in range(m - 1, -1, -1):
        val = (ranked[i] * m) / (i + 1)
        running_min = min(running_min, val)
        q[i] = running_min
    out = np.empty(m, dtype="float64")
    out[order] = np.clip(q, 0.0, 1.0)
    return [round(float(x), 8) for x in out]
