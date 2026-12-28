"""Typed schemas for Phase 3 positional predictive models, validation, and outputs."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

from app.positional.factors.schemas import ControlGateResult


class ModelTaskType(StrEnum):
    """Prediction objective type."""

    BASELINE = "baseline"
    REGRESSION = "regression"
    CLASSIFICATION = "classification"
    RANKING = "ranking"


class ModelAvailabilityStatus(StrEnum):
    """Runtime availability of a model based on installed dependencies."""

    AVAILABLE = "AVAILABLE"
    UNAVAILABLE_DEPENDENCY = "UNAVAILABLE_DEPENDENCY"


class ModelApprovalStatus(StrEnum):
    """Governance approval state — models are NEVER auto-approved after training."""

    EXPERIMENTAL = "experimental"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"


class ModelDependencyUnavailableError(RuntimeError):
    """Raised explicitly when an optional ML library (e.g. lightgbm/xgboost) is missing."""


class PredictionRecord(BaseModel):
    """Canonical per-security, per-date prediction output schema."""

    symbol: str
    signal_date: str
    expected_excess_return_20d: float | None = None
    prob_outperform_tri: float | None = None
    cross_sectional_rank: int | None = None
    cross_sectional_percentile: float | None = None
    model_name: str
    model_version: str
    prediction_uncertainty: float | None = None
    factor_explanation: dict[str, Any] = Field(default_factory=dict)
    data_coverage_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    missing_count: int = Field(default=0, ge=0)
    gate_results: list[ControlGateResult] = Field(default_factory=list)
    hard_gate_passed: bool = True
    ev_net: float | None = None
    is_actionable: bool = False
    prediction_timestamp: datetime
    feature_available_at: str | None = None


class WalkForwardFold(BaseModel):
    """Stored chronological walk-forward split metadata."""

    fold_id: int
    train_start: str
    train_end: str
    val_start: str
    val_end: str
    purge_days: int
    embargo_days: int
    n_train: int
    n_val: int


class ExpectedValueResult(BaseModel):
    """Cost-aware expected value calculation separating gross and net returns."""

    prob_outperform: float | None
    mean_positive_return: float | None
    mean_abs_negative_return: float | None
    round_trip_cost: float
    ev_gross: float | None
    ev_net: float | None
    hard_gate_passed: bool
    is_actionable: bool
    reason: str
