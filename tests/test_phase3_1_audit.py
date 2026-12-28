"""Phase 3.1 technical audit tests verifying edge cases, leakage safety, and orchestration.

All sample data is synthetic and temporary; no real market performance is claimed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app.positional.labels.targets import build_20d_excess_return_labels
from app.positional.models.expected_value import compute_cost_aware_ev
from app.positional.models.metrics import (
    compute_classification_metrics,
    compute_ranking_metrics,
    compute_regression_metrics,
)
from app.positional.models.ml_models import ElasticNetRegressorModel
from app.positional.models.pipeline import run_walk_forward_experiment
from app.shared.experiments.registry import ModelRegistry


def test_target_missing_session_does_not_misalign_benchmark_dates() -> None:
    dates = pd.bdate_range("2024-01-01", periods=30, tz="UTC")
    bench = pd.DataFrame(
        {
            "index_name": ["NIFTY_500_TRI"] * 30,
            "timestamp": dates,
            "close": [1000.0 + i for i in range(30)],
        }
    )
    # Remove one session (day 5) from stock prices -> shifts will misalign against benchmark
    stock_dates = dates.delete(5)
    prices = pd.DataFrame(
        {
            "symbol": ["HALTCO"] * len(stock_dates),
            "timestamp": stock_dates,
            "close": [100.0 + i for i in range(len(stock_dates))],
        }
    )
    labels = build_20d_excess_return_labels(prices, bench)
    # For signal day 0, stock t+21 lands on wrong calendar date -> MUST be NaN, not misaligned return
    row0 = labels.loc[labels["signal_date"] == dates[0]].iloc[0]
    assert pd.isna(row0["y_excess_return"])
    assert pd.isna(row0["y_outperform"])


def test_metrics_small_sample_and_single_class_edge_cases() -> None:
    # Regression with < 3 valid rows returns None cleanly
    r_small = compute_regression_metrics([0.01, 0.02], [0.01, 0.03])
    assert r_small["spearman_ic"] is None
    assert r_small["decile_spread"] is None

    # Classification with single class returns mcc=None instead of crashing
    c_single = compute_classification_metrics([1, 1, 1], [0.6, 0.7, 0.8])
    assert c_single["mcc"] is None
    assert c_single["brier_score"] is not None

    # Ranking with single-row date and ties handled cleanly
    df = pd.DataFrame(
        {
            "signal_date": ["2024-01-01", "2024-01-02", "2024-01-02"],
            "y_excess_return": [0.01, 0.02, 0.02],
            "pred_score": [0.5, 0.4, 0.6],
        }
    )
    rk = compute_ranking_metrics(df)
    assert rk["pairwise_accuracy"] is None  # only tied pair exists


def test_ev_rejects_negative_return_magnitude_inputs() -> None:
    with pytest.raises(ValueError, match="mean_positive_return"):
        compute_cost_aware_ev(
            prob_outperform=0.6,
            mean_positive_return=-0.02,
            mean_abs_negative_return=0.03,
        )
    with pytest.raises(ValueError, match="mean_abs_negative_return"):
        compute_cost_aware_ev(
            prob_outperform=0.6,
            mean_positive_return=0.05,
            mean_abs_negative_return=-0.01,
        )


def test_registry_artifact_save_reload_and_require_approved_guard(tmp_path: Path) -> None:
    rng = np.random.default_rng(7)
    X = pd.DataFrame({"f1": rng.normal(size=30), "f2": rng.normal(size=30)})
    y = pd.Series(0.4 * X["f1"] + rng.normal(scale=0.05, size=30))
    model = ElasticNetRegressorModel(alpha=0.01, random_state=7).fit(X, y)

    reg = ModelRegistry(tmp_path / "models")
    entry = reg.register(
        model_name="elasticnet_regression",
        model_version="1.0.0",
        track="positional",
        task_type="regression",
        train_date_start="2023-01-01",
        train_date_end="2023-12-31",
        feature_registry_version="1.0.0-phase2",
        feature_ids=["f1", "f2"],
        validation_results={"spearman_ic": 0.1},
        random_seed=7,
    )
    saved_path = reg.save_artifact(entry.model_id, model)
    assert saved_path.exists()

    reloaded = reg.load_artifact(entry.model_id)
    assert np.allclose(reloaded.predict(X), model.predict(X))

    # Unapproved model cannot pass production gate
    with pytest.raises(PermissionError, match="pending_review"):
        reg.require_approved(entry.model_id)


def test_end_to_end_walk_forward_experiment_orchestrator() -> None:
    rng = np.random.default_rng(42)
    dates = pd.bdate_range("2022-01-03", periods=100, tz="UTC")
    rows = []
    for d in dates:
        exit_d = d + pd.Timedelta(days=28)
        for sym in ("A", "B", "C", "D"):
            f1 = float(rng.normal())
            f2 = float(rng.normal())
            y = 0.02 * f1 - 0.01 * f2 + float(rng.normal(scale=0.005))
            rows.append(
                {
                    "symbol": sym,
                    "signal_date": d,
                    "exit_date": exit_d,
                    "f1": f1,
                    "f2": f2,
                    "y_excess_return": y,
                }
            )
    panel = pd.DataFrame(rows)

    result = run_walk_forward_experiment(
        panel,
        feature_cols=["f1", "f2"],
        model_factory=lambda: ElasticNetRegressorModel(alpha=0.001, random_state=42),
        holdout_trading_days=20,
        min_train_dates=30,
        val_window_dates=10,
        step_dates=10,
        embargo_dates=5,
    )
    assert len(result["folds"]) >= 1
    assert result["holdout_rows"] == 80  # 20 dates * 4 symbols
    assert not result["oos_predictions"].empty
    assert result["regression_metrics"]["spearman_ic"] is not None
    assert result["ranking_metrics"]["ndcg"] is not None
