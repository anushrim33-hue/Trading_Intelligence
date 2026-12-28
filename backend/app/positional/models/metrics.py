"""Evaluation metrics for regression, classification, and cross-sectional ranking.

Accuracy is explicitly NOT used as a primary metric.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from sklearn.metrics import (
    brier_score_loss,
    log_loss,
    matthews_corrcoef,
    mean_absolute_error,
    mean_squared_error,
    ndcg_score,
    precision_score,
    recall_score,
)


def compute_regression_metrics(
    y_true: pd.Series | np.ndarray,
    y_pred: pd.Series | np.ndarray,
    *,
    dates: pd.Series | None = None,
) -> dict[str, float | None]:
    """Compute Spearman IC, Pearson IC, IC IR, MAE, RMSE, and decile spread."""
    yt = np.asarray(y_true, dtype="float64")
    yp = np.asarray(y_pred, dtype="float64")
    mask = np.isfinite(yt) & np.isfinite(yp)
    yt, yp = yt[mask], yp[mask]
    if len(yt) < 3:
        return {
            "spearman_ic": None,
            "pearson_ic": None,
            "ic_ir": None,
            "mae": None,
            "rmse": None,
            "decile_spread": None,
        }

    sp = float(spearmanr(yt, yp).statistic) if np.std(yt) > 0 and np.std(yp) > 0 else None
    pr = float(pearsonr(yt, yp).statistic) if np.std(yt) > 0 and np.std(yp) > 0 else None
    mae = float(mean_absolute_error(yt, yp))
    rmse = float(np.sqrt(mean_squared_error(yt, yp)))

    ic_ir: float | None = None
    if dates is not None:
        d_series = pd.Series(np.asarray(dates)[mask])
        tmp = pd.DataFrame({"date": d_series, "yt": yt, "yp": yp})
        daily_ics = []
        for _, grp in tmp.groupby("date"):
            if len(grp) >= 3 and grp["yt"].std() > 0 and grp["yp"].std() > 0:
                val = spearmanr(grp["yt"], grp["yp"]).statistic
                if np.isfinite(val):
                    daily_ics.append(float(val))
        if len(daily_ics) >= 2 and np.std(daily_ics, ddof=1) > 0:
            ic_ir = float(np.mean(daily_ics) / np.std(daily_ics, ddof=1))

    # Decile spread (top 10% predicted minus bottom 10% predicted realized return)
    decile_spread: float | None = None
    if len(yt) >= 10:
        order = np.argsort(yp)
        k = max(1, len(yt) // 10)
        decile_spread = float(np.mean(yt[order[-k:]]) - np.mean(yt[order[:k]]))

    return {
        "spearman_ic": sp,
        "pearson_ic": pr,
        "ic_ir": ic_ir,
        "mae": mae,
        "rmse": rmse,
        "decile_spread": decile_spread,
    }


def compute_classification_metrics(
    y_true: pd.Series | np.ndarray,
    y_prob: pd.Series | np.ndarray,
    *,
    threshold: float = 0.5,
    n_bins: int = 10,
) -> dict[str, float | None]:
    """Compute Brier score, log loss, ECE calibration, MCC, precision, and recall."""
    yt = np.asarray(y_true, dtype="float64")
    yp = np.asarray(y_prob, dtype="float64")
    mask = np.isfinite(yt) & np.isfinite(yp)
    yt, yp = yt[mask].astype(int), np.clip(yp[mask], 1e-6, 1.0 - 1e-6)
    if len(yt) < 2:
        return {
            "brier_score": None,
            "log_loss": None,
            "ece": None,
            "mcc": None,
            "precision": None,
            "recall": None,
        }

    pred_cls = (yp >= threshold).astype(int)
    brier = float(brier_score_loss(yt, yp))
    ll = float(log_loss(yt, yp, labels=[0, 1]))
    mcc = float(matthews_corrcoef(yt, pred_cls)) if len(set(yt)) > 1 else None
    prec = float(precision_score(yt, pred_cls, zero_division=0))
    rec = float(recall_score(yt, pred_cls, zero_division=0))

    # Expected Calibration Error (ECE)
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        in_bin = (yp >= bins[i]) & (yp < bins[i + 1] if i < n_bins - 1 else yp <= bins[i + 1])
        if np.any(in_bin):
            ece += (np.sum(in_bin) / len(yp)) * abs(float(np.mean(yt[in_bin])) - float(np.mean(yp[in_bin])))

    return {
        "brier_score": brier,
        "log_loss": ll,
        "ece": float(ece),
        "mcc": mcc,
        "precision": prec,
        "recall": rec,
    }


def compute_ranking_metrics(
    df: pd.DataFrame,
    *,
    date_col: str = "signal_date",
    target_col: str = "y_excess_return",
    score_col: str = "pred_score",
) -> dict[str, float | None]:
    """Compute NDCG, pairwise ranking accuracy, and top-decile mean realized return."""
    work = df[[date_col, target_col, score_col]].dropna().copy()
    if work.empty:
        return {
            "ndcg": None,
            "pairwise_accuracy": None,
            "top_decile_mean_return": None,
        }

    ndcgs: list[float] = []
    pair_correct = 0
    pair_total = 0
    top_decile_rets: list[float] = []

    for _, grp in work.groupby(date_col):
        yt = grp[target_col].to_numpy(dtype="float64")
        ys = grp[score_col].to_numpy(dtype="float64")
        if len(yt) < 2:
            continue

        # Shift relevance to non-negative for NDCG
        rel = yt - yt.min()
        if rel.max() > 0:
            ndcgs.append(float(ndcg_score(rel.reshape(1, -1), ys.reshape(1, -1))))

        # Pairwise ranking accuracy strictly within date group
        for i in range(len(yt)):
            for j in range(i + 1, len(yt)):
                if yt[i] == yt[j]:
                    continue
                pair_total += 1
                if (yt[i] - yt[j]) * (ys[i] - ys[j]) > 0:
                    pair_correct += 1

        k = max(1, len(yt) // 10)
        order = np.argsort(ys)
        top_decile_rets.append(float(np.mean(yt[order[-k:]])))

    return {
        "ndcg": float(np.mean(ndcgs)) if ndcgs else None,
        "pairwise_accuracy": (pair_correct / pair_total) if pair_total > 0 else None,
        "top_decile_mean_return": float(np.mean(top_decile_rets)) if top_decile_rets else None,
    }
