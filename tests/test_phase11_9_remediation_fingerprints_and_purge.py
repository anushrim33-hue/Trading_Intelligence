"""Phase 11.9 Remediation — Fingerprint Identity & Walk-Forward Purge Integrity Tests."""

from __future__ import annotations

import pandas as pd
from fastapi.testclient import TestClient

from app.main import app
from app.research.dataset_engine import get_all_fingerprints, get_trading_dates
from app.research.fingerprints import (
    compute_feature_configuration_fingerprint,
    compute_research_dataset_fingerprint,
    compute_source_data_fingerprint,
    compute_target_configuration_fingerprint,
    compute_validation_configuration_fingerprint,
)
from app.research.walk_forward import (
    filter_and_purge_fold_observations,
    generate_walk_forward_folds,
)

client = TestClient(app)


# --- PART B: Fingerprint Integrity Tests ---

def test_phase11_8_source_fingerprint_preserved_and_distinct_from_research() -> None:
    fps = get_all_fingerprints()
    expected_src = "16946387d2ccdd7c9cfef1288e4e52a4099c0bcce5524b5b83c8db72d01523ed"
    assert fps["source_data_fingerprint"] == expected_src
    # All derived fingerprint identities MUST be distinct from source_data_fingerprint
    assert fps["research_dataset_exploratory_fingerprint"] != expected_src
    assert fps["research_dataset_ml_fingerprint"] != expected_src
    assert fps["research_dataset_intraday_fingerprint"] != expected_src
    assert fps["feature_configuration_fingerprint"] != expected_src
    assert fps["target_configuration_fingerprint"] != expected_src
    assert fps["research_dataset_exploratory_fingerprint"] != fps["research_dataset_ml_fingerprint"]


def test_fingerprint_determinism_and_sensitivity() -> None:
    src1 = compute_source_data_fingerprint()
    src2 = compute_source_data_fingerprint()
    assert src1 == src2

    f1 = compute_feature_configuration_fingerprint(
        feature_set_version="v1", track="TRACK_A", feature_specs=[{"name": "a", "lookback_days": 5}, {"name": "b", "lookback_days": 10}]
    )
    f2 = compute_feature_configuration_fingerprint(
        feature_set_version="v1", track="TRACK_A", feature_specs=[{"name": "b", "lookback_days": 10}, {"name": "a", "lookback_days": 5}]
    )
    f3 = compute_feature_configuration_fingerprint(
        feature_set_version="v1", track="TRACK_A", feature_specs=[{"name": "a", "lookback_days": 20}, {"name": "b", "lookback_days": 10}]
    )
    assert f1 == f2  # order independent
    assert f1 != f3  # changed lookback changes fingerprint

    t1 = compute_target_configuration_fingerprint(
        target_version="v1", track="TRACK_A", target_specs=[{"name": "fwd_ret_20d", "horizon": "20d"}], horizon_days=20
    )
    t2 = compute_target_configuration_fingerprint(
        target_version="v1", track="TRACK_A", target_specs=[{"name": "fwd_ret_20d", "horizon": "20d"}], horizon_days=30
    )
    assert t1 != t2

    d1 = compute_research_dataset_fingerprint(
        source_data_fingerprint=src1, track="TRACK_A", dataset_id="ds1", dataset_schema_version="s1",
        date_coverage="2017-2026", universe_definition="EQ", eligibility_policy="p1",
        feature_configuration_fingerprint=f1, target_configuration_fingerprint=t1,
        generation_config={"a": 1, "b": 2}, content_digest="1" * 64,
    )
    d_reordered = compute_research_dataset_fingerprint(
        source_data_fingerprint=src1, track="TRACK_A", dataset_id="ds1", dataset_schema_version="s1",
        date_coverage="2017-2026", universe_definition="EQ", eligibility_policy="p1",
        feature_configuration_fingerprint=f1, target_configuration_fingerprint=t1,
        generation_config={"b": 2, "a": 1}, content_digest="1" * 64,
    )
    d_diff_content = compute_research_dataset_fingerprint(
        source_data_fingerprint=src1, track="TRACK_A", dataset_id="ds1", dataset_schema_version="s1",
        date_coverage="2017-2026", universe_definition="EQ", eligibility_policy="p1",
        feature_configuration_fingerprint=f1, target_configuration_fingerprint=t1,
        generation_config={"a": 1, "b": 2}, content_digest="2" * 64,
    )
    d_diff_src = compute_research_dataset_fingerprint(
        source_data_fingerprint="0" * 64, track="TRACK_A", dataset_id="ds1", dataset_schema_version="s1",
        date_coverage="2017-2026", universe_definition="EQ", eligibility_policy="p1",
        feature_configuration_fingerprint=f1, target_configuration_fingerprint=t1,
        generation_config={"a": 1, "b": 2}, content_digest="1" * 64,
    )
    assert d1 == d_reordered
    assert d1 != d_diff_content
    assert d1 != d_diff_src

    v1 = compute_validation_configuration_fingerprint(
        source_data_fingerprint=src1, mode="expanding", horizon_days=20, train_days=756, val_days=126, test_days=126, purge_days=20, step_days=126
    )
    v2 = compute_validation_configuration_fingerprint(
        source_data_fingerprint=src1, mode="rolling", horizon_days=20, train_days=756, val_days=126, test_days=126, purge_days=20, step_days=126
    )
    assert v1 != v2


# --- PART C: Walk-Forward Purge & Temporal Leakage Tests ---

def test_walk_forward_purge_exact_boundary_and_fail_closed() -> None:
    dates = get_trading_dates()
    src_fp = compute_source_data_fingerprint()

    valid = generate_walk_forward_folds(
        dates, mode="expanding", horizon_days=20, train_days=756, val_days=126, test_days=126, purge_days=20, dataset_fingerprint=src_fp
    )
    assert valid.all_boundaries_verified is True
    for f in valid.folds:
        assert f.boundary_check_passed is True
        assert f.fold_status == "FOLD_VALIDATED"
        assert f.train_target_end_max < f.val_start
        assert f.val_target_end_max < f.test_start
        assert f.validation_configuration_fingerprint != src_fp

    # Fail-closed when purge_days < horizon_days
    bad = generate_walk_forward_folds(
        dates, mode="expanding", horizon_days=20, train_days=756, val_days=126, test_days=126, purge_days=5, dataset_fingerprint=src_fp
    )
    assert bad.all_boundaries_verified is False
    assert all(not f.boundary_check_passed for f in bad.folds)
    assert all(f.fold_status == "INVALID_INSUFFICIENT_PURGE" for f in bad.folds)
    assert all(f.eligibility_status == "BLOCKED" for f in bad.folds)


def test_observation_level_multi_security_purge_prevents_boundary_leak() -> None:
    dates = get_trading_dates()[:1100]
    plan = generate_walk_forward_folds(
        dates, mode="rolling", horizon_days=20, train_days=756, val_days=126, test_days=126, purge_days=20
    )
    fold = plan.folds[0]

    # Build synthetic rows right on boundary for two securities (one with missing trading days!)
    obs = pd.DataFrame([
        # Valid: ends strictly before val_start
        {"symbol": "AAA", "trade_date": fold.train_end, "target_end_date": fold.train_target_end_max},
        # Invalid: ends ON val_start -> MUST be purged!
        {"symbol": "BBB", "trade_date": fold.train_end, "target_end_date": fold.val_start},
        # Invalid: ends AFTER val_start -> MUST be purged!
        {"symbol": "BBB", "trade_date": fold.train_end, "target_end_date": fold.val_end},
        # Valid validation row ending before test_start
        {"symbol": "AAA", "trade_date": fold.val_start, "target_end_date": fold.val_target_end_max},
        # Invalid validation row ending ON test_start -> MUST be purged!
        {"symbol": "BBB", "trade_date": fold.val_end, "target_end_date": fold.test_start},
        # Test row
        {"symbol": "AAA", "trade_date": fold.test_start, "target_end_date": fold.test_end},
    ])

    res = filter_and_purge_fold_observations(obs, fold)
    assert res["train_rows"] == 1
    assert res["purged_train_target_windows"] == 2
    assert res["val_rows"] == 1
    assert res["purged_val_target_windows"] == 1
    assert res["train_val_leak_free"] is True
    assert res["val_test_leak_free"] is True


def test_remediated_api_exposes_distinct_fingerprints() -> None:
    r_rd = client.get("/api/v1/research/readiness")
    assert r_rd.status_code == 200
    rd = r_rd.json()
    assert rd["source_data_fingerprint"] != rd["research_dataset_fingerprint"]
    assert rd["source_data_fingerprint"] != rd["feature_configuration_fingerprint"]
    assert rd["source_data_fingerprint"] != rd["target_configuration_fingerprint"]

    r_wf = client.get("/api/v1/research/validation/folds?mode=expanding&purge_days=20")
    assert r_wf.status_code == 200
    wf = r_wf.json()
    assert wf["all_boundaries_verified"] is True
    assert wf["validation_configuration_fingerprint"] != wf["source_data_fingerprint"]
