"""Statistical, ML, and Learning-to-Rank positional models (Track A only).

Strict dependency policy:
- Never silently substitutes another model if `lightgbm` or `xgboost` is missing.
- Raises `ModelDependencyUnavailableError` explicitly when unavailable.
"""

from __future__ import annotations

import importlib.util
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import ElasticNet, LogisticRegression

from app.positional.models.schemas import (
    ModelAvailabilityStatus,
    ModelDependencyUnavailableError,
)
from app.positional.models.validation import FoldPreprocessor


def _is_installed(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def get_model_availability() -> dict[str, ModelAvailabilityStatus]:
    """Report runtime dependency availability for every Phase 3 model."""
    return {
        "fixed_weight_50_factor_baseline": ModelAvailabilityStatus.AVAILABLE,
        "plain_momentum_12_1_baseline": ModelAvailabilityStatus.AVAILABLE,
        "elasticnet_regression": ModelAvailabilityStatus.AVAILABLE,
        "logistic_regression": ModelAvailabilityStatus.AVAILABLE,
        "pairwise_ranking": ModelAvailabilityStatus.AVAILABLE,
        "lightgbm_regression": (
            ModelAvailabilityStatus.AVAILABLE
            if _is_installed("lightgbm")
            else ModelAvailabilityStatus.UNAVAILABLE_DEPENDENCY
        ),
        "lightgbm_classification": (
            ModelAvailabilityStatus.AVAILABLE
            if _is_installed("lightgbm")
            else ModelAvailabilityStatus.UNAVAILABLE_DEPENDENCY
        ),
        "xgboost_regression": (
            ModelAvailabilityStatus.AVAILABLE
            if _is_installed("xgboost")
            else ModelAvailabilityStatus.UNAVAILABLE_DEPENDENCY
        ),
        "xgboost_classification": (
            ModelAvailabilityStatus.AVAILABLE
            if _is_installed("xgboost")
            else ModelAvailabilityStatus.UNAVAILABLE_DEPENDENCY
        ),
    }


class ElasticNetRegressorModel:
    """Statistical regression model using fold-isolated preprocessing."""

    model_name = "elasticnet_regression"
    model_version = "1.0.0"

    def __init__(
        self,
        *,
        alpha: float = 0.05,
        l1_ratio: float = 0.5,
        random_state: int = 42,
    ) -> None:
        self.alpha = alpha
        self.l1_ratio = l1_ratio
        self.random_state = random_state
        self.preprocessor = FoldPreprocessor()
        self.estimator = ElasticNet(
            alpha=alpha, l1_ratio=l1_ratio, random_state=random_state, max_iter=5000
        )

    def fit(self, X_train: pd.DataFrame, y_train: pd.Series) -> ElasticNetRegressorModel:
        mask = pd.to_numeric(y_train, errors="coerce").notna()
        Xt = self.preprocessor.fit_transform(X_train.loc[mask])
        yt = pd.to_numeric(y_train.loc[mask], errors="coerce").to_numpy(dtype="float64")
        self.estimator.fit(Xt, yt)
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        Xt = self.preprocessor.transform(X)
        return np.asarray(self.estimator.predict(Xt), dtype="float64")


class LogisticClassifierModel:
    """Statistical classification model predicting P(outperform Nifty 500 TRI)."""

    model_name = "logistic_regression"
    model_version = "1.0.0"

    def __init__(self, *, C: float = 1.0, random_state: int = 42) -> None:
        self.C = C
        self.random_state = random_state
        self.preprocessor = FoldPreprocessor()
        self.estimator = LogisticRegression(C=C, random_state=random_state, max_iter=1000)

    def fit(self, X_train: pd.DataFrame, y_train: pd.Series) -> LogisticClassifierModel:
        mask = pd.to_numeric(y_train, errors="coerce").notna()
        Xt = self.preprocessor.fit_transform(X_train.loc[mask])
        yt = pd.to_numeric(y_train.loc[mask], errors="coerce").astype(int).to_numpy()
        self.estimator.fit(Xt, yt)
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        Xt = self.preprocessor.transform(X)
        return np.asarray(self.estimator.predict_proba(Xt)[:, 1], dtype="float64")


class PairwiseRankingModel:
    """Pairwise learning-to-rank model grouped strictly by prediction date.

    Guarantees that no stock pair ever crosses date boundaries.
    """

    model_name = "pairwise_ranking"
    model_version = "1.0.0"

    def __init__(
        self,
        *,
        C: float = 1.0,
        random_state: int = 42,
        max_pairs_per_date: int = 500,
    ) -> None:
        self.C = C
        self.random_state = random_state
        self.max_pairs_per_date = max_pairs_per_date
        self.preprocessor = FoldPreprocessor()
        self.estimator = LogisticRegression(
            C=C, fit_intercept=False, random_state=random_state, max_iter=1000
        )

    def _build_pairs(
        self,
        X_scaled: pd.DataFrame,
        y: pd.Series,
        dates: pd.Series,
    ) -> tuple[np.ndarray, np.ndarray]:
        rng = np.random.default_rng(self.random_state)
        diff_rows: list[np.ndarray] = []
        labels: list[int] = []

        yv = pd.to_numeric(y, errors="coerce").to_numpy(dtype="float64")
        xv = X_scaled.to_numpy(dtype="float64")
        dt_series = pd.Series(dates).reset_index(drop=True)

        for _, grp in dt_series.groupby(dt_series):
            idxs = grp.index.to_numpy()
            if len(idxs) < 2:
                continue
            date_pairs: list[tuple[int, int, int]] = []
            for a_pos in range(len(idxs)):
                i = int(idxs[a_pos])
                if not np.isfinite(yv[i]):
                    continue
                for b_pos in range(a_pos + 1, len(idxs)):
                    j = int(idxs[b_pos])
                    if not np.isfinite(yv[j]) or yv[i] == yv[j]:
                        continue
                    label = 1 if yv[i] > yv[j] else 0
                    date_pairs.append((i, j, label))
            if len(date_pairs) > self.max_pairs_per_date:
                chosen = rng.choice(len(date_pairs), size=self.max_pairs_per_date, replace=False)
                date_pairs = [date_pairs[int(k)] for k in chosen]
            for i, j, label in date_pairs:
                diff_rows.append(xv[i] - xv[j])
                labels.append(label)

        if not diff_rows:
            raise ValueError("No valid within-date pairs could be constructed for ranking.")
        return np.vstack(diff_rows), np.asarray(labels, dtype=int)

    def fit(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        dates_train: pd.Series,
    ) -> PairwiseRankingModel:
        Xt = self.preprocessor.fit_transform(X_train)
        X_pairs, y_pairs = self._build_pairs(Xt.reset_index(drop=True), y_train.reset_index(drop=True), dates_train)
        self.estimator.fit(X_pairs, y_pairs)
        return self

    def predict_scores(self, X: pd.DataFrame) -> np.ndarray:
        Xt = self.preprocessor.transform(X).to_numpy(dtype="float64")
        coef = np.asarray(self.estimator.coef_, dtype="float64").reshape(-1)
        return Xt @ coef


class _OptionalBoostedModel:
    """Base guard for optional LightGBM / XGBoost models (never silently substituted)."""

    required_package: str
    model_name: str
    model_version: str = "1.0.0"

    def _require_package(self) -> Any:
        if not _is_installed(self.required_package):
            raise ModelDependencyUnavailableError(
                f"Model '{self.model_name}' requires optional dependency "
                f"'{self.required_package}', which is not installed. "
                "No silent fallback substitution is performed."
            )
        return __import__(self.required_package)


class LightGBMRegressorModel(_OptionalBoostedModel):
    required_package = "lightgbm"
    model_name = "lightgbm_regression"

    def __init__(self, **params: Any) -> None:
        self._require_package()
        self.params = params


class LightGBMClassifierModel(_OptionalBoostedModel):
    required_package = "lightgbm"
    model_name = "lightgbm_classification"

    def __init__(self, **params: Any) -> None:
        self._require_package()
        self.params = params


class XGBoostRegressorModel(_OptionalBoostedModel):
    required_package = "xgboost"
    model_name = "xgboost_regression"

    def __init__(self, **params: Any) -> None:
        self._require_package()
        self.params = params


class XGBoostClassifierModel(_OptionalBoostedModel):
    required_package = "xgboost"
    model_name = "xgboost_classification"

    def __init__(self, **params: Any) -> None:
        self._require_package()
        self.params = params
