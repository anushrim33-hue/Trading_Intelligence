"""Phase 9.2 completion tests: CSCV PBO, strategy/pattern validation runners, trial ledger, governance."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.governance.model_approval import ModelGovernanceRegistry
from app.governance.multiple_testing import ExperimentTrialLedger
from app.governance.pattern_validation import validate_pattern_batch
from app.governance.schemas import ModelLifecycleState, TrackIdentity
from app.governance.statistical_tests import compute_cscv_pbo
from app.governance.strategy_validation import validate_strategy_batch


def test_cscv_pbo_computes_exact_combinatorial_splits_and_validates_inputs() -> None:
    rng = np.random.default_rng(42)
    # 60 obs x 4 strategies with n_blocks=6 -> C(6,3) = 20 symmetric splits
    mat = rng.normal(0.001, 0.01, size=(60, 4))
    res = compute_cscv_pbo(mat, n_blocks=6)
    assert res["method"] == "CSCV"
    assert res["n_splits"] == 20
    assert res["n_blocks"] == 6
    assert 0.0 <= float(res["pbo"]) <= 1.0

    with pytest.raises(ValueError, match="even integer"):
        compute_cscv_pbo(mat, n_blocks=5)
    with pytest.raises(ValueError, match="at least 2 candidate strategies"):
        compute_cscv_pbo(mat[:, :1], n_blocks=4)
    bad = mat.copy()
    bad[0, 0] = np.nan
    with pytest.raises(ValueError, match="NaN"):
        compute_cscv_pbo(bad, n_blocks=4)


def test_strategy_and_pattern_validation_runners() -> None:
    rng = np.random.default_rng(7)
    s_rets = {
        "STRAT_CS_MOM": pd.Series(rng.normal(0.002, 0.01, 80)),
        "STRAT_SHORT": pd.Series([0.01, -0.01]),
    }
    bench = pd.Series(rng.normal(0.0005, 0.009, 80))
    sv = validate_strategy_batch(s_rets, track=TrackIdentity.POSITIONAL, benchmark_returns=bench)
    by_s = sv.set_index("strategy_id")
    assert by_s.loc["STRAT_CS_MOM", "status"] == "EVALUATED"
    assert by_s.loc["STRAT_CS_MOM", "dsr"] is not None
    assert by_s.loc["STRAT_SHORT", "status"] == "INSUFFICIENT_DATA"

    fwd = pd.Series(rng.normal(0.003, 0.01, 60))
    flags = {
        "PAT_VOL_CONTRACTION": pd.Series([i % 2 == 0 for i in range(60)]),
        "PAT_RARE": pd.Series([i == 0 for i in range(60)]),
    }
    pv = validate_pattern_batch(flags, fwd, track=TrackIdentity.POSITIONAL, min_occurrences=10, is_real_oos=False)
    by_p = pv.set_index("pattern_id")
    assert by_p.loc["PAT_VOL_CONTRACTION", "status"] == "EVALUATED"
    assert bool(by_p.loc["PAT_VOL_CONTRACTION", "oos_validated"]) is False
    assert by_p.loc["PAT_RARE", "status"] == "INSUFFICIENT_OCCURRENCES"


def test_trial_ledger_and_duplicate_model_registration_blocked() -> None:
    ledger = ExperimentTrialLedger()
    ledger.record_trial(track=TrackIdentity.POSITIONAL, trial_kind="strategy", entity_id="S1", succeeded=True, summary_metric=1.2)
    ledger.record_trial(track=TrackIdentity.POSITIONAL, trial_kind="strategy", entity_id="S2", succeeded=False, summary_metric=-0.4)
    ledger.record_trial(track=TrackIdentity.INTRADAY, trial_kind="model", entity_id="I1", succeeded=False)
    assert ledger.total_trials(TrackIdentity.POSITIONAL) == 2
    assert ledger.total_trials(TrackIdentity.INTRADAY) == 1
    assert ledger.total_trials() == 3

    gov = ModelGovernanceRegistry()
    gov.register(
        model_id="DUP1", track=TrackIdentity.POSITIONAL, model_name="m",
        dataset_version="1", feature_version="1", target_definition="20d",
        training_period="2020..2022", validation_period="2023..2024",
    )
    with pytest.raises(ValueError, match="already registered"):
        gov.register(
            model_id="DUP1", track=TrackIdentity.POSITIONAL, model_name="m",
            dataset_version="1", feature_version="1", target_definition="20d",
            training_period="2020..2022", validation_period="2023..2024",
        )
    # Rejected model cannot later enter paper trading
    gov.transition("DUP1", ModelLifecycleState.REJECTED, approver="lead", rationale="failed review")
    with pytest.raises(ValueError, match="Invalid transition"):
        gov.transition("DUP1", ModelLifecycleState.APPROVED_FOR_PAPER_TRADING, approver="lead", rationale="override")
