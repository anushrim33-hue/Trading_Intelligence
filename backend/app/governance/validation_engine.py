"""End-to-end governance validation orchestrator failing closed on missing inputs/gates."""

from __future__ import annotations

import numpy as np

from app.governance.cost_stress import run_cost_stress_scenarios
from app.governance.reporting import build_validation_report
from app.governance.schemas import DataIntegrityGateResult, TrackIdentity, ValidationReport
from app.governance.statistical_tests import (
    block_bootstrap_mean_ci,
    compute_deflated_sharpe_ratio,
    estimate_pbo,
)


def run_governance_validation_pipeline(
    *,
    track: TrackIdentity,
    entity_id: str,
    integrity_gate: DataIntegrityGateResult,
    oos_returns: np.ndarray | list[float],
    gross_return: float,
    base_total_cost: float,
    num_trials: int = 1,
    is_scores: np.ndarray | None = None,
    oos_scores: np.ndarray | None = None,
    is_real_market_data: bool = False,
) -> ValidationReport:
    """Execute fail-closed governance validation: gate -> stats -> cost stress -> report."""
    if integrity_gate.track != track:
        raise ValueError(
            f"Track mismatch: integrity_gate.track={integrity_gate.track.value} != {track.value}"
        )
    if not integrity_gate.passed:
        return build_validation_report(
            track=track,
            entity_id=entity_id,
            software_correctness="BLOCKED_BY_DATA_INTEGRITY_GATE",
            statistical_validity="NOT_EVALUATED",
            oos_predictive_evidence="NONE",
            net_trading_performance="NOT_EVALUATED",
            paper_trading_readiness="REJECTED_DATA_INTEGRITY",
            details={"rejection_reasons": integrity_gate.rejection_reasons},
        )

    dsr = compute_deflated_sharpe_ratio(oos_returns, num_trials=num_trials)
    boot_ci = block_bootstrap_mean_ci(oos_returns)
    pbo = estimate_pbo(is_scores, oos_scores) if (is_scores is not None and oos_scores is not None) else None
    stress = run_cost_stress_scenarios(gross_return=gross_return, base_total_cost=base_total_cost)

    stat_status = (
        "VALIDATED_SIGNIFICANT"
        if (dsr is not None and dsr >= 0.95 and is_real_market_data)
        else "SYNTHETIC_OR_INSUFFICIENT_EVIDENCE"
    )
    readiness = (
        "ELIGIBLE_FOR_HUMAN_REVIEW"
        if (is_real_market_data and dsr is not None and dsr >= 0.95 and stress[0].survives_positive)
        else "NOT_READY_REQUIRES_REAL_DATA_AND_REVIEW"
    )

    return build_validation_report(
        track=track,
        entity_id=entity_id,
        software_correctness="VERIFIED",
        statistical_validity=stat_status,
        oos_predictive_evidence="REAL_OOS" if is_real_market_data else "SYNTHETIC_ONLY",
        net_trading_performance="POSITIVE_BASE_COST" if stress[0].survives_positive else "NON_POSITIVE_AFTER_COST",
        paper_trading_readiness=readiness,
        details={
            "dsr": dsr,
            "bootstrap_mean_ci_95": boot_ci,
            "pbo_approx": pbo,
            "cost_stress": [s.model_dump() for s in stress],
        },
    )
