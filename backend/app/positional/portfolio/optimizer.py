"""Modular portfolio optimizer with covariance shrinkage and explicit fallback reporting."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from app.positional.portfolio.schemas import (
    OptimizationResult,
    OptimizerObjective,
    PortfolioConstraints,
)


def _regularized_cov(cov_matrix: np.ndarray, shrinkage: float = 0.15) -> np.ndarray:
    """Shrink sample covariance toward its diagonal to handle singularity/instability."""
    cov = np.nan_to_num(cov_matrix, nan=0.0, posinf=0.0, neginf=0.0)
    cov = 0.5 * (cov + cov.T)
    diag = np.diag(np.maximum(np.diag(cov), 1e-8))
    return (1.0 - shrinkage) * cov + shrinkage * diag


def optimize_portfolio(
    symbols: list[str],
    cov_df: pd.DataFrame,
    *,
    objective: OptimizerObjective = OptimizerObjective.MIN_VARIANCE,
    expected_returns: dict[str, float] | None = None,
    constraints: PortfolioConstraints | None = None,
    risk_aversion: float = 2.0,
    shrinkage: float = 0.15,
) -> OptimizationResult:
    """Solve a constrained long-only portfolio optimization problem."""
    cfg = constraints or PortfolioConstraints()
    syms = [s.strip().upper() for s in symbols if s.strip().upper() in cov_df.index]
    n = len(syms)
    if n == 0:
        return OptimizationResult(
            objective=objective,
            weights={},
            solver_status="no_valid_assets",
            fallback_used=True,
            explanation="No symbols had valid covariance entries.",
        )

    max_gross = min(cfg.max_gross_exposure, 1.0 - cfg.min_cash_reserve)
    if n * cfg.max_single_stock_weight < max_gross:
        target_gross = n * cfg.max_single_stock_weight
    else:
        target_gross = max_gross

    raw_cov = cov_df.loc[syms, syms].to_numpy(dtype="float64")
    cov = _regularized_cov(raw_cov, shrinkage=shrinkage)
    vols = np.sqrt(np.maximum(np.diag(cov), 1e-12))
    mu = np.array(
        [float((expected_returns or {}).get(s, 0.0)) for s in syms],
        dtype="float64",
    )

    x0 = np.full(n, target_gross / n, dtype="float64")
    bounds = [(0.0, cfg.max_single_stock_weight) for _ in range(n)]
    eq_constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - target_gross}]

    def _port_var(w: np.ndarray) -> float:
        return float(w @ cov @ w)

    def _loss(w: np.ndarray) -> float:
        var = _port_var(w)
        vol = np.sqrt(max(var, 1e-12))
        if objective == OptimizerObjective.MIN_VARIANCE:
            return var
        if objective == OptimizerObjective.MEAN_VARIANCE:
            return float(-(w @ mu) + 0.5 * risk_aversion * var)
        if objective == OptimizerObjective.RETURN_RISK_PENALTY:
            return float(-(w @ mu) + risk_aversion * vol)
        if objective == OptimizerObjective.MAX_DIVERSIFICATION:
            div_ratio = float((w @ vols) / vol)
            return -div_ratio
        if objective == OptimizerObjective.RISK_PARITY:
            mrc = cov @ w
            rc = w * mrc
            target_rc = var / n
            return float(np.sum((rc - target_rc) ** 2))
        return var

    res = minimize(
        _loss,
        x0,
        method="SLSQP",
        bounds=bounds,
        constraints=eq_constraints,
        options={"maxiter": 300, "ftol": 1e-9},
    )

    fallback_used = not bool(res.success)
    w_opt = x0 if fallback_used else np.asarray(res.x, dtype="float64")
    w_opt = np.clip(w_opt, 0.0, cfg.max_single_stock_weight)

    port_var = max(float(w_opt @ cov @ w_opt), 0.0)
    port_vol = float(np.sqrt(port_var))
    port_ret = float(w_opt @ mu) if expected_returns is not None else None

    mrc = cov @ w_opt
    rc = w_opt * mrc
    rc_pct = {
        syms[i]: round(float(rc[i] / port_var), 6) if port_var > 0 else 0.0
        for i in range(n)
    }

    violations: list[str] = []
    if float(np.sum(w_opt)) > max_gross + 1e-5:
        violations.append("MAX_GROSS_EXPOSURE_EXCEEDED")
    if float(np.max(w_opt)) > cfg.max_single_stock_weight + 1e-5:
        violations.append("MAX_SINGLE_STOCK_WEIGHT_EXCEEDED")

    return OptimizationResult(
        objective=objective,
        weights={syms[i]: round(float(w_opt[i]), 8) for i in range(n)},
        expected_return=round(port_ret, 8) if port_ret is not None else None,
        estimated_volatility=round(port_vol, 8),
        risk_contributions=rc_pct,
        constraint_violations=violations,
        solver_status="converged" if res.success else f"fallback:{res.message}",
        fallback_used=fallback_used,
        explanation=(
            f"SLSQP converged for {objective.value} with shrinkage={shrinkage}."
            if not fallback_used
            else f"SLSQP did not converge; explicitly fell back to capped equal-weight ({res.message})."
        ),
    )
