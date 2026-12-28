"""Phase 3 tests: targets, walk-forward validation, metrics, baselines, ML models, EV, registry.

All fixtures are synthetic test data only; no fabricated real market results.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app.positional.factors.gates import evaluate_symbol_control_gates
from app.positional.factors.registry import DEFAULT_REGISTRY
from app.positional.labels.targets import build_20d_excess_return_labels
from app.positional.models.baselines import FixedWeightBaselineModel, PlainMomentum12_1Baseline
from app.positional.models.expected_value import compute_cost_aware_ev
from app.positional.models.metrics import (
    compute_classification_metrics,
    compute_ranking_metrics,
    compute_regression_metrics,
)
from app.positional.models.ml_models import (
    ElasticNetRegressorModel,
    LightGBMRegressorModel,
    LogisticClassifierModel,
    PairwiseRankingModel,
    XGBoostClassifierModel,
    get_model_availability,
)
from app.positional.models.pipeline import build_prediction_records
from app.positional.models.schemas import (
    ModelAvailabilityStatus,
    ModelDependencyUnavailableError,
)
from app.positional.models.validation import (
    FoldPreprocessor,
    generate_purged_walk_forward_folds,
    split_final_holdout,
)
from app.shared.experiments.registry import ModelRegistry


def _make_synthetic_panel(n_dates: int = 80, symbols: list[str] | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    syms = symbols or ["S1", "S2", "S3", "S4", "S5"]
    dates = pd.bdate_range("2024-01-01", periods=n_dates, tz="Asia/Kolkata") + pd.Timedelta(hours=15, minutes=30)
    dates_utc = dates.tz_convert("UTC")

    price_rows = []
    for i, sym in enumerate(syms):
        for t, ts in enumerate(dates_utc):
            close = 100.0 * ((1.0 + 0.001 * (i + 1)) ** t)
            price_rows.append({"symbol": sym, "timestamp": ts, "close": close})
    bench_rows = [
        {"index_name": "NIFTY_500_TRI", "timestamp": ts, "close": 1000.0 * ((1.0 + 0.002) ** t)}
        for t, ts in enumerate(dates_utc)
    ]
    return pd.DataFrame(price_rows), pd.DataFrame(bench_rows)


def test_target_execution_timing_and_no_same_close_leakage() -> None:
    prices, bench = _make_synthetic_panel(n_dates=30, symbols=["S1"])
    labels = build_20d_excess_return_labels(prices, bench)

    # Row 0: signal=t0, entry=t1 (next session close), exit=t21 (20 sessions later)
    d = sorted(prices["timestamp"].unique())
    row0 = labels.iloc[0]
    assert row0["signal_date"] == d[0]
    assert row0["entry_date"] == d[1]
    assert row0["exit_date"] == d[21]
    assert row0["label_available_at"] == d[21]

    # Hand-check excess return over [t1, t21]
    s1_t1 = float(prices.loc[prices["timestamp"] == d[1], "close"].iloc[0])
    s1_t21 = float(prices.loc[prices["timestamp"] == d[21], "close"].iloc[0])
    b_t1 = float(bench.loc[bench["timestamp"] == d[1], "close"].iloc[0])
    b_t21 = float(bench.loc[bench["timestamp"] == d[21], "close"].iloc[0])
    expected_excess = ((s1_t21 / s1_t1) - 1.0) - ((b_t21 / b_t1) - 1.0)
    assert abs(float(row0["y_excess_return"]) - expected_excess) < 1e-12
    assert row0["y_outperform"] == (1.0 if expected_excess > 0 else 0.0)

    # Tail rows without t+21 remain NaN (never fabricated as zero)
    assert pd.isna(labels.iloc[-1]["y_excess_return"])
    assert pd.isna(labels.iloc[-1]["y_outperform"])


def test_purged_embargoed_walk_forward_and_holdout_and_fold_preprocessor() -> None:
    dates = pd.bdate_range("2022-01-03", periods=140, tz="UTC")
    df = pd.DataFrame(
        {
            "signal_date": dates,
            "exit_date": dates + pd.Timedelta(days=28),  # overlapping 20-session window
            "f1": np.linspace(1.0, 140.0, 140),
        }
    )

    dev, holdout = split_final_holdout(df, holdout_trading_days=20)
    assert len(holdout) == 20
    assert dev["signal_date"].max() < holdout["signal_date"].min()

    folds = generate_purged_walk_forward_folds(
        dev,
        min_train_dates=40,
        val_window_dates=20,
        step_dates=20,
        embargo_dates=5,
    )
    assert len(folds) >= 1
    for train_idx, val_idx, meta in folds:
        # Strict chronological + purge check: every train exit_date < val_start
        val_start = dev.loc[val_idx, "signal_date"].min()
        assert dev.loc[train_idx, "exit_date"].max() < val_start
        assert meta.embargo_days == 5

    # FoldPreprocessor fits ONLY on training fold
    prep = FoldPreprocessor()
    X_tr = pd.DataFrame({"a": [1.0, 2.0, 3.0, np.nan]})
    X_va = pd.DataFrame({"a": [100.0]})
    prep.fit_transform(X_tr)
    va_out = prep.transform(X_va)
    assert float(va_out.iloc[0, 0]) == 4.0  # clipped to +4 std from train stats


def test_baselines_ml_models_pairwise_ranking_and_optional_dependency_guard() -> None:
    rng = np.random.default_rng(42)
    n = 60
    dates = np.repeat(pd.bdate_range("2024-01-01", periods=6, tz="UTC"), 10)
    X = pd.DataFrame({"f1": rng.normal(size=n), "f2": rng.normal(size=n)})
    y_reg = pd.Series(0.5 * X["f1"] - 0.3 * X["f2"] + rng.normal(scale=0.1, size=n))
    y_cls = (y_reg > 0).astype(int)

    en = ElasticNetRegressorModel(alpha=0.01, random_state=42).fit(X.iloc[:40], y_reg.iloc[:40])
    preds = en.predict(X.iloc[40:])
    assert len(preds) == 20

    lr = LogisticClassifierModel(random_state=42).fit(X.iloc[:40], y_cls.iloc[:40])
    probs = lr.predict_proba(X.iloc[40:])
    assert np.all((probs >= 0.0) & (probs <= 1.0))

    # Pairwise ranking grouped strictly by date
    ranker = PairwiseRankingModel(random_state=42).fit(X.iloc[:40], y_reg.iloc[:40], pd.Series(dates[:40]))
    scores = ranker.predict_scores(X.iloc[40:])
    assert len(scores) == 20

    # Metrics (non-accuracy primary)
    reg_m = compute_regression_metrics(y_reg.iloc[40:], preds, dates=pd.Series(dates[40:]))
    assert reg_m["spearman_ic"] is not None
    cls_m = compute_classification_metrics(y_cls.iloc[40:], probs)
    assert cls_m["brier_score"] is not None and cls_m["ece"] is not None
    rnk_df = pd.DataFrame({"signal_date": dates[40:], "y_excess_return": y_reg.iloc[40:].values, "pred_score": scores})
    rnk_m = compute_ranking_metrics(rnk_df)
    assert rnk_m["ndcg"] is not None and rnk_m["pairwise_accuracy"] is not None

    # Optional dependencies explicitly reported (no silent substitution)
    avail = get_model_availability()
    if avail["lightgbm_regression"] == ModelAvailabilityStatus.UNAVAILABLE_DEPENDENCY:
        with pytest.raises(ModelDependencyUnavailableError):
            LightGBMRegressorModel()
    if avail["xgboost_classification"] == ModelAvailabilityStatus.UNAVAILABLE_DEPENDENCY:
        with pytest.raises(ModelDependencyUnavailableError):
            XGBoostClassifierModel()

    # Baselines reuse Phase 2 registry cleanly
    norm = {f.factor_id: pd.DataFrame({"symbol": ["AAA"], "normalized_z": [1.0]}) for f in DEFAULT_REGISTRY.scoring_factors()}
    fw = FixedWeightBaselineModel().predict(norm, ["AAA"])
    assert abs(float(fw.loc[0, "composite_score"]) - 1.0) < 1e-9

    prices, _ = _make_synthetic_panel(n_dates=260, symbols=["AAA", "BBB"])
    mom = PlainMomentum12_1Baseline().predict(prices, prices["timestamp"].max())
    assert set(mom["symbol"]) == {"AAA", "BBB"}


def test_cost_aware_ev_prediction_records_and_model_registry(tmp_path: Path) -> None:
    # EV formula: 0.6 * 0.05 - 0.4 * 0.03 - 0.005 = 0.03 - 0.012 - 0.005 = 0.013
    ev_ok = compute_cost_aware_ev(
        prob_outperform=0.6,
        mean_positive_return=0.05,
        mean_abs_negative_return=0.03,
        round_trip_cost=0.005,
        hard_gate_passed=True,
    )
    assert abs((ev_ok.ev_net or 0.0) - 0.013) < 1e-9
    assert ev_ok.is_actionable is True

    # Failed hard gate blocks actionability despite positive EV
    ev_blocked = compute_cost_aware_ev(
        prob_outperform=0.6,
        mean_positive_return=0.05,
        mean_abs_negative_return=0.03,
        round_trip_cost=0.005,
        hard_gate_passed=False,
    )
    assert ev_blocked.is_actionable is False

    # Missing prediction remains None (never zero)
    gates = evaluate_symbol_control_gates(symbol="AAA", pit_integrity_ok=True, universe_member_ok=True, beta=1.0, amihud_illiquidity=0.2)
    recs = build_prediction_records(
        symbols=["AAA", "BBB"],
        signal_date="2025-01-02T15:30:00+05:30",
        model_name="elasticnet_regression",
        model_version="1.0.0",
        expected_returns={"AAA": 0.02, "BBB": None},
        probabilities={"AAA": 0.6, "BBB": None},
        gate_results_by_symbol={"AAA": gates},
        mean_positive_return=0.05,
        mean_abs_negative_return=0.03,
    )
    by_sym = {r.symbol: r for r in recs}
    assert by_sym["BBB"].expected_excess_return_20d is None
    assert by_sym["BBB"].is_actionable is False

    # Model registry NEVER auto-approves
    reg = ModelRegistry(tmp_path / "models")
    entry = reg.register(
        model_name="elasticnet_regression",
        model_version="1.0.0",
        track="positional",
        task_type="regression",
        train_date_start="2020-01-01",
        train_date_end="2023-12-31",
        feature_registry_version="1.0.0-phase2",
        feature_ids=[f.factor_id for f in DEFAULT_REGISTRY.scoring_factors()],
        validation_results={"spearman_ic": None},
        random_seed=42,
    )
    assert entry.approval_status == "pending_review"
    assert reg.get(entry.model_id) is not None
