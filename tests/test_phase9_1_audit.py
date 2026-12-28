"""Phase 9.1 audit tests: governance security, end-to-end validation engine, factor validation, p-value guards."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.governance.factor_validation import validate_factor_batch
from app.governance.model_approval import ModelGovernanceRegistry
from app.governance.purged_cv import evaluate_data_integrity_gate
from app.governance.schemas import ModelLifecycleState, TrackIdentity
from app.governance.statistical_tests import benjamini_hochberg_fdr, bonferroni_adjust
from app.governance.validation_engine import run_governance_validation_pipeline


def test_model_governance_blocks_holdout_exposure_empty_metrics_and_cross_track() -> None:
    gov = ModelGovernanceRegistry()
    gov.register(
        model_id="M_POS",
        track=TrackIdentity.POSITIONAL,
        model_name="elasticnet",
        dataset_version="1.0",
        feature_version="1.0",
        target_definition="20d",
        training_period="2019..2022",
        validation_period="2023..2024",
        metrics={},  # empty empirical evidence
    )
    gov.transition("M_POS", ModelLifecycleState.DEVELOPMENT, approver="lead", rationale="dev")
    gov.transition("M_POS", ModelLifecycleState.INTERNAL_VALIDATION, approver="lead", rationale="iv")
    gov.transition("M_POS", ModelLifecycleState.INDEPENDENT_VALIDATION, approver="lead", rationale="ind")

    # Holdout exposure blocks paper-trading approval
    with pytest.raises(PermissionError, match="holdout was exposed"):
        gov.transition(
            "M_POS",
            ModelLifecycleState.APPROVED_FOR_PAPER_TRADING,
            approver="committee",
            rationale="approve",
            holdout_exposed=True,
        )

    # Empty metrics block paper-trading approval
    with pytest.raises(PermissionError, match="missing empirical validation metrics"):
        gov.transition(
            "M_POS",
            ModelLifecycleState.APPROVED_FOR_PAPER_TRADING,
            approver="committee",
            rationale="approve",
            holdout_exposed=False,
        )

    # Cross-track access blocked
    with pytest.raises(ValueError, match="Track mismatch"):
        gov.require_track("M_POS", TrackIdentity.INTRADAY)


def test_validation_engine_orchestrator_fails_closed_on_gate_failure() -> None:
    rng = np.random.default_rng(42)
    rets = rng.normal(0.002, 0.01, 100)

    bad_gate = evaluate_data_integrity_gate(
        track=TrackIdentity.POSITIONAL,
        pit_ok=False,
        survivorship_ok=True,
        corporate_actions_ok=True,
        timestamps_ok=True,
        no_duplicates_ok=True,
        benchmark_ok=True,
        labels_ok=True,
    )
    blocked = run_governance_validation_pipeline(
        track=TrackIdentity.POSITIONAL,
        entity_id="M1",
        integrity_gate=bad_gate,
        oos_returns=rets,
        gross_return=0.05,
        base_total_cost=0.01,
    )
    assert blocked.paper_trading_readiness == "REJECTED_DATA_INTEGRITY"

    good_gate = evaluate_data_integrity_gate(
        track=TrackIdentity.POSITIONAL,
        pit_ok=True,
        survivorship_ok=True,
        corporate_actions_ok=True,
        timestamps_ok=True,
        no_duplicates_ok=True,
        benchmark_ok=True,
        labels_ok=True,
    )
    ok_syn = run_governance_validation_pipeline(
        track=TrackIdentity.POSITIONAL,
        entity_id="M1",
        integrity_gate=good_gate,
        oos_returns=rets,
        gross_return=0.05,
        base_total_cost=0.01,
        is_real_market_data=False,
    )
    assert ok_syn.paper_trading_readiness == "NOT_READY_REQUIRES_REAL_DATA_AND_REVIEW"


def test_factor_validation_batch_and_pvalue_guards() -> None:
    rng = np.random.default_rng(5)
    x1 = rng.normal(size=40)
    y = pd.Series(0.5 * x1 + rng.normal(scale=0.1, size=40))
    fdf = pd.DataFrame({"F01": x1, "F02": rng.normal(size=40)})

    out = validate_factor_batch(
        fdf,
        y,
        track=TrackIdentity.POSITIONAL,
        factor_ids=["F01", "F02", "F31"],  # F31 missing -> NOT_AVAILABLE
    )
    by_id = out.set_index("factor_id")
    assert by_id.loc["F01", "status"] == "EVALUATED"
    assert by_id.loc["F01", "fdr_q_value"] < 0.05
    assert by_id.loc["F31", "status"] == "NOT_AVAILABLE"

    with pytest.raises(ValueError, match="Invalid p-value"):
        bonferroni_adjust([0.05, -0.1])
    with pytest.raises(ValueError, match="Invalid p-value"):
        benjamini_hochberg_fdr([0.05, float("nan")])
