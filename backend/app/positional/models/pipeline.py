"""End-to-end positional prediction record assembly pipeline."""

from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd

from app.positional.factors.schemas import ControlGateResult
from app.positional.models.expected_value import compute_cost_aware_ev
from app.positional.models.metrics import compute_ranking_metrics, compute_regression_metrics
from app.positional.models.schemas import PredictionRecord, WalkForwardFold
from app.positional.models.validation import generate_purged_walk_forward_folds, split_final_holdout


def run_walk_forward_experiment(
    panel_df: pd.DataFrame,
    feature_cols: list[str],
    model_factory,
    *,
    date_col: str = "signal_date",
    label_end_col: str = "exit_date",
    target_col: str = "y_excess_return",
    holdout_trading_days: int = 504,
    min_train_dates: int = 60,
    val_window_dates: int = 20,
    step_dates: int = 20,
    embargo_dates: int = 5,
) -> dict[str, object]:
    """Run an end-to-end chronological walk-forward train -> validate -> predict -> evaluate loop.

    Holdout dates are strictly excluded from fold training and selection.
    """
    dev_df, holdout_df = split_final_holdout(
        panel_df,
        date_col=date_col,
        holdout_trading_days=holdout_trading_days,
    )
    folds = generate_purged_walk_forward_folds(
        dev_df,
        date_col=date_col,
        label_end_col=label_end_col,
        min_train_dates=min_train_dates,
        val_window_dates=val_window_dates,
        step_dates=step_dates,
        embargo_dates=embargo_dates,
    )
    if not folds:
        raise ValueError("Insufficient history to generate any purged walk-forward folds.")

    oos_frames: list[pd.DataFrame] = []
    fold_metadata: list[WalkForwardFold] = []

    for train_idx, val_idx, fold_meta in folds:
        model = model_factory()
        X_train = dev_df.loc[train_idx, feature_cols]
        y_train = dev_df.loc[train_idx, target_col]
        X_val = dev_df.loc[val_idx, feature_cols]

        model.fit(X_train, y_train)
        preds = model.predict(X_val)

        fold_oos = dev_df.loc[val_idx, ["symbol", date_col, target_col]].copy()
        fold_oos["pred_score"] = preds
        fold_oos["fold_id"] = fold_meta.fold_id
        oos_frames.append(fold_oos)
        fold_metadata.append(fold_meta)

    oos_df = pd.concat(oos_frames, ignore_index=True)
    reg_metrics = compute_regression_metrics(
        oos_df[target_col],
        oos_df["pred_score"],
        dates=oos_df[date_col],
    )
    rank_metrics = compute_ranking_metrics(
        oos_df,
        date_col=date_col,
        target_col=target_col,
        score_col="pred_score",
    )

    return {
        "folds": fold_metadata,
        "oos_predictions": oos_df,
        "regression_metrics": reg_metrics,
        "ranking_metrics": rank_metrics,
        "holdout_rows": int(len(holdout_df)),
        "dev_rows": int(len(dev_df)),
    }


def build_prediction_records(
    *,
    symbols: list[str],
    signal_date: str | pd.Timestamp,
    model_name: str,
    model_version: str,
    expected_returns: dict[str, float | None] | None = None,
    probabilities: dict[str, float | None] | None = None,
    uncertainties: dict[str, float | None] | None = None,
    coverage_pct_map: dict[str, float] | None = None,
    missing_count_map: dict[str, int] | None = None,
    gate_results_by_symbol: dict[str, list[ControlGateResult]] | None = None,
    explanations_by_symbol: dict[str, dict] | None = None,
    feature_available_at: str | None = None,
    mean_positive_return: float | None = None,
    mean_abs_negative_return: float | None = None,
    round_trip_cost: float = 0.003,
) -> list[PredictionRecord]:
    """Assemble ranked, cost-aware, gate-checked `PredictionRecord` outputs.

    Missing predictions remain `None` (never fabricated as zero).
    """
    sig_ts = pd.Timestamp(signal_date)
    if sig_ts.tzinfo is None:
        sig_ts = sig_ts.tz_localize("UTC")
    else:
        sig_ts = sig_ts.tz_convert("UTC")
    sig_iso = sig_ts.isoformat()
    now_utc = datetime.now(timezone.utc)

    clean_syms = sorted({s.strip().upper() for s in symbols})
    exp_map = expected_returns or {}
    prob_map = probabilities or {}

    # Rank based on expected excess return (or probability if regression absent)
    rank_basis = pd.Series(
        {
            s: exp_map.get(s) if exp_map.get(s) is not None else prob_map.get(s)
            for s in clean_syms
        },
        dtype="float64",
    )
    ranks = rank_basis.rank(ascending=False, method="min")
    pcts = rank_basis.rank(ascending=True, pct=True)

    records: list[PredictionRecord] = []
    for sym in clean_syms:
        exp_ret = exp_map.get(sym)
        if exp_ret is not None and not np.isfinite(exp_ret):
            exp_ret = None
        prob = prob_map.get(sym)
        if prob is not None and not np.isfinite(prob):
            prob = None

        gates = (gate_results_by_symbol or {}).get(sym, [])
        hard_ok = all(
            not (g.is_hard_gate and g.outcome.value == "FAIL") for g in gates
        )

        ev = compute_cost_aware_ev(
            prob_outperform=prob,
            mean_positive_return=mean_positive_return,
            mean_abs_negative_return=mean_abs_negative_return,
            round_trip_cost=round_trip_cost,
            hard_gate_passed=hard_ok,
        )

        r_val = ranks.get(sym)
        p_val = pcts.get(sym)
        records.append(
            PredictionRecord(
                symbol=sym,
                signal_date=sig_iso,
                expected_excess_return_20d=exp_ret,
                prob_outperform_tri=prob,
                cross_sectional_rank=int(r_val) if pd.notna(r_val) else None,
                cross_sectional_percentile=float(p_val) if pd.notna(p_val) else None,
                model_name=model_name,
                model_version=model_version,
                prediction_uncertainty=(uncertainties or {}).get(sym),
                factor_explanation=(explanations_by_symbol or {}).get(sym, {}),
                data_coverage_pct=float((coverage_pct_map or {}).get(sym, 0.0)),
                missing_count=int((missing_count_map or {}).get(sym, 0)),
                gate_results=gates,
                hard_gate_passed=hard_ok,
                ev_net=ev.ev_net,
                is_actionable=ev.is_actionable,
                prediction_timestamp=now_utc,
                feature_available_at=feature_available_at,
            )
        )

    return records
