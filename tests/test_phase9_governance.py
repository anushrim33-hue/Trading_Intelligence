"""Phase 9 tests: statistical validation, purged CV, holdout protection, cost stress, governance lifecycle."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.governance.cost_stress import run_cost_stress_scenarios
from app.governance.model_approval import ModelGovernanceRegistry
from app.governance.purged_cv import (
    enforce_untouched_holdout,
    evaluate_data_integrity_gate,
    generate_purged_cv_splits,
)
from app.governance.reporting import build_validation_report
from app.governance.schemas import ModelLifecycleState, TrackIdentity
from app.governance.statistical_tests import (
    benjamini_hochberg_fdr,
    block_bootstrap_mean_ci,
    bonferroni_adjust,
    compute_deflated_sharpe_ratio,
    estimate_pbo,
)


def test_statistical_tests_dsr_pbo_bootstrap_and_multiple_testing() -> None:
    rng = np.random.default_rng(42)
    pos_rets = rng.normal(0.002, 0.01, 200)
    dsr_single = compute_deflated_sharpe_ratio(pos_rets, num_trials=1)
    dsr_many = compute_deflated_sharpe_ratio(pos_rets, num_trials=50)
    assert dsr_single is not None and dsr_many is not None
    assert dsr_single > dsr_many  # multiple testing penalizes Sharpe

    # PBO detects overfit IS winner falling below OOS median
    is_scores = np.array([[0.9, 0.5, 0.2], [0.8, 0.6, 0.1]])
    oos_scores = np.array([[0.1, 0.5, 0.6], [0.2, 0.7, 0.4]])
    assert estimate_pbo(is_scores, oos_scores) == 1.0

    # Block bootstrap CI
    ci = block_bootstrap_mean_ci(pos_rets, block_size=5, n_bootstrap=200, random_state=42)
    assert ci is not None and ci[0] < ci[1]

    # Multiple-testing adjustments
    raw_p = [0.001, 0.02, 0.20]
    assert bonferroni_adjust(raw_p)[1] == pytest.approx(0.06)
    fdr = benjamini_hochberg_fdr(raw_p)
    assert all(0.0 <= q <= 1.0 for q in fdr)
    assert fdr[0] <= fdr[1] <= fdr[2]


def test_purged_cv_holdout_protection_and_data_integrity_gate() -> None:
    dates = pd.bdate_range("2023-01-02", periods=60, tz="UTC")
    df = pd.DataFrame(
        {
            "signal_date": dates,
            "exit_date": dates + pd.Timedelta(days=10),
        }
    )
    splits = generate_purged_cv_splits(df, n_splits=4, embargo_rows=3)
    assert len(splits) == 4
    for train_idx, val_idx in splits:
        assert len(set(train_idx) & set(val_idx)) == 0
        val_start = df.loc[val_idx, "signal_date"].min()
        before = df.loc[train_idx]
        before = before.loc[before["signal_date"] < val_start]
        if not before.empty:
            assert before["exit_date"].max() < val_start

    # Holdout contamination blocked
    with pytest.raises(ValueError, match="Final holdout contamination"):
        enforce_untouched_holdout("2024-12-31", "2024-12-01")

    gate_fail = evaluate_data_integrity_gate(
        track=TrackIdentity.POSITIONAL,
        pit_ok=True,
        survivorship_ok=False,
        corporate_actions_ok=True,
        timestamps_ok=True,
        no_duplicates_ok=True,
        benchmark_ok=True,
        labels_ok=True,
    )
    assert gate_fail.passed is False
    assert "FAILED:survivorship_free" in gate_fail.rejection_reasons


def test_cost_stress_scenarios_and_governance_lifecycle_and_reporting() -> None:
    stress = run_cost_stress_scenarios(gross_return=0.015, base_total_cost=0.006)
    by_name = {s.scenario_name: s for s in stress}
    assert by_name["cost_1.0x"].survives_positive is True
    assert by_name["cost_3.0x"].survives_positive is False
    assert all(s.is_placeholder_cost_model for s in stress)

    gov = ModelGovernanceRegistry()
    m = gov.register(
        model_id="POS_EN_V1",
        track=TrackIdentity.POSITIONAL,
        model_name="elasticnet_regression",
        dataset_version="1.0.0",
        feature_version="1.0.0-phase2",
        target_definition="20d_excess_return_t1_to_t21",
        training_period="2018-01-01..2022-12-31",
        validation_period="2023-01-01..2024-12-31",
    )
    assert m.state == ModelLifecycleState.RESEARCH

    # Self-approval / auto-approval blocked
    with pytest.raises(PermissionError):
        gov.transition("POS_EN_V1", ModelLifecycleState.DEVELOPMENT, approver="auto", rationale="auto")

    # Skipping lifecycle stages blocked
    with pytest.raises(ValueError, match="Invalid transition"):
        gov.transition(
            "POS_EN_V1",
            ModelLifecycleState.APPROVED_FOR_PAPER_TRADING,
            approver="human_lead",
            rationale="skip",
        )

    # Sequential human-authorized promotion
    m = gov.transition("POS_EN_V1", ModelLifecycleState.DEVELOPMENT, approver="quant_lead", rationale="dev start")
    m = gov.transition("POS_EN_V1", ModelLifecycleState.INTERNAL_VALIDATION, approver="quant_lead", rationale="internal pass")
    assert len(m.audit_history) == 3

    rep = build_validation_report(
        track=TrackIdentity.POSITIONAL,
        entity_id="POS_EN_V1",
        software_correctness="VERIFIED_BY_SYNTHETIC_TESTS",
        statistical_validity="NOT_YET_VALIDATED_ON_REAL_DATA",
        oos_predictive_evidence="NONE",
        net_trading_performance="NONE",
        paper_trading_readiness="NOT_READY_REQUIRES_REAL_DATA",
    )
    assert rep.track == TrackIdentity.POSITIONAL
    assert rep.paper_trading_readiness == "NOT_READY_REQUIRES_REAL_DATA"
