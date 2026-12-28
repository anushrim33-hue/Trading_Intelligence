"""Phase 11.9 — Predictive Research Intelligence & Dataset Engineering Tests."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.research.dataset_engine import (
    build_exploratory_track_a_dataset,
    get_canonical_fingerprint,
    get_trading_dates,
    run_leakage_checks,
)
from app.research.feature_catalog import (
    TRACK_A_FEATURE_NAMES,
    compute_daily_features,
)
from app.research.target_engine import generate_track_a_targets
from app.research.walk_forward import generate_walk_forward_folds

client = TestClient(app)


def _synthetic_ohlcv(n: int = 260) -> tuple[pd.DataFrame, pd.DataFrame]:
    dates = pd.bdate_range("2022-01-03", periods=n).strftime("%Y-%m-%d").tolist()
    close = np.linspace(100.0, 150.0, n)
    stock = pd.DataFrame({
        "trade_date": dates,
        "symbol": "TESTCO",
        "isin": "INE000T01010",
        "series": "EQ",
        "open": close - 0.5,
        "high": close + 1.0,
        "low": close - 1.0,
        "close": close,
        "volume": np.full(n, 10000.0),
    })
    bench = pd.DataFrame({
        "trade_date": dates,
        "bench_close": np.linspace(10000.0, 12000.0, n),
    })
    return stock, bench


def test_canonical_fingerprint_matches_phase11_8_baseline() -> None:
    fp = get_canonical_fingerprint()
    assert fp == "16946387d2ccdd7c9cfef1288e4e52a4099c0bcce5524b5b83c8db72d01523ed"


def test_features_are_strictly_backward_looking_no_future_leakage() -> None:
    stock, bench = _synthetic_ohlcv(260)
    f1 = compute_daily_features(stock, bench)

    # Perturb the final future bar massively
    stock_future_shock = stock.copy()
    stock_future_shock.loc[259, ["open", "high", "low", "close"]] = [999.0, 1000.0, 998.0, 999.0]
    f2 = compute_daily_features(stock_future_shock, bench)

    # Every historical row before index 259 must remain bit-for-bit identical
    for col in TRACK_A_FEATURE_NAMES:
        pd.testing.assert_series_equal(
            f1[col].iloc[:259],
            f2[col].iloc[:259],
            check_names=False,
        )

    # Insufficient lookback stays NaN (never zero-filled)
    assert pd.isna(f1["ret_20d"].iloc[10])
    assert pd.isna(f1["sma_200_ratio"].iloc[100])


def test_target_generation_20d_relative_and_incomplete_exclusion() -> None:
    stock, bench = _synthetic_ohlcv(60)
    tdf = generate_track_a_targets(stock, bench, horizon_days=20)
    # Last 20 rows must be incomplete & NaN label
    assert int((~tdf["target_complete"]).sum()) == 20
    assert tdf["outperf_label_20d"].iloc[-20:].isna().all()
    # First row exact 20D return check
    expected_stock = stock["close"].iloc[20] / stock["close"].iloc[0] - 1.0
    expected_bench = bench["bench_close"].iloc[20] / bench["bench_close"].iloc[0] - 1.0
    assert tdf["fwd_ret_20d"].iloc[0] == pytest.approx(expected_stock)
    assert tdf["bench_fwd_ret_20d"].iloc[0] == pytest.approx(expected_bench)
    assert tdf["rel_ret_20d"].iloc[0] == pytest.approx(expected_stock - expected_bench)


def test_leakage_checker_detects_target_overlap_and_duplicates() -> None:
    stock, bench = _synthetic_ohlcv(40)
    tdf = generate_track_a_targets(stock, bench, horizon_days=20)
    clean = run_leakage_checks(tdf, TRACK_A_FEATURE_NAMES, ["fwd_ret_20d"])
    assert clean["passed"] is True

    bad_overlap = run_leakage_checks(tdf, ["ret_1d", "fwd_ret_20d"], ["fwd_ret_20d"])
    assert bad_overlap["passed"] is False
    assert bad_overlap["target_feature_overlap"] == ["fwd_ret_20d"]

    dup = pd.concat([tdf, tdf.iloc[[0]]], ignore_index=True)
    bad_dup = run_leakage_checks(dup, TRACK_A_FEATURE_NAMES, ["fwd_ret_20d"])
    assert bad_dup["passed"] is False
    assert bad_dup["duplicate_symbol_date_count"] == 1


def test_walk_forward_chronological_separation_expanding_and_rolling() -> None:
    dates = get_trading_dates()
    assert len(dates) >= 2000
    exp = generate_walk_forward_folds(dates, mode="expanding", train_days=756, val_days=126, test_days=126, purge_days=20)
    assert exp.split_policy == "CHRONOLOGICAL_ONLY_NO_RANDOM_SPLIT"
    assert exp.fold_count >= 5
    for f in exp.folds:
        assert f.train_end < f.val_start < f.val_end < f.test_start < f.test_end

    rol = generate_walk_forward_folds(dates, mode="rolling", train_days=756, val_days=126, test_days=126, purge_days=20)
    assert rol.fold_count == exp.fold_count
    assert all(f.train_days == 756 for f in rol.folds)


def test_exploratory_dataset_build_real_parquet_and_no_leakage() -> None:
    res = build_exploratory_track_a_dataset(symbols=["RELIANCE", "TCS"], write_parquet=False)
    assert res["eligibility_status"] == "RESEARCH_READY_WITH_LIMITATIONS"
    assert res["symbols_count"] == 2
    assert res["output_rows"] > 4000
    # 20 trailing incomplete rows per symbol + 2016-12-30 pre-TRI boundary row (2 * 21 = 42)
    assert res["exclusion_summary"]["incomplete_20d_target_horizon"] >= 40
    assert res["leakage_checks"]["passed"] is True


def test_phase11_9_api_endpoints() -> None:
    r_rd = client.get("/api/v1/research/readiness")
    assert r_rd.status_code == 200
    rd = r_rd.json()
    assert rd["track_a_ml_training_status"] == "BLOCKED"
    assert rd["track_b_intraday_status"] == "BLOCKED"
    assert rd["track_a_exploratory_status"] == "RESEARCH_READY_WITH_LIMITATIONS"

    assert client.get("/api/v1/research/datasets").status_code == 200
    assert client.get("/api/v1/research/features").json()["track_a_count"] == 26
    assert client.get("/api/v1/research/targets").status_code == 200
    assert client.get("/api/v1/research/validation/folds?mode=expanding").status_code == 200
    assert client.get("/api/v1/research/experiments").status_code == 200
    assert client.get("/api/v1/research/blockers").status_code == 200

    r_b = client.post("/api/v1/research/datasets/exploratory/build", json={"symbols": ["INFY"], "write_parquet": False})
    assert r_b.status_code == 200
    assert r_b.json()["leakage_checks"]["passed"] is True
