"""Typed schemas for Phase 9 validation, stress testing, and model governance."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class TrackIdentity(StrEnum):
    """Strict track separation enforced across every validation manifest."""

    POSITIONAL = "positional"
    INTRADAY = "intraday"


class ModelLifecycleState(StrEnum):
    """Formal governance lifecycle — models NEVER auto-approve."""

    RESEARCH = "RESEARCH"
    DEVELOPMENT = "DEVELOPMENT"
    INTERNAL_VALIDATION = "INTERNAL_VALIDATION"
    INDEPENDENT_VALIDATION = "INDEPENDENT_VALIDATION"
    APPROVED_FOR_PAPER_TRADING = "APPROVED_FOR_PAPER_TRADING"
    PAPER_MONITORING = "PAPER_MONITORING"
    RETIRED = "RETIRED"
    REJECTED = "REJECTED"


ALLOWED_TRANSITIONS: dict[ModelLifecycleState, set[ModelLifecycleState]] = {
    ModelLifecycleState.RESEARCH: {ModelLifecycleState.DEVELOPMENT, ModelLifecycleState.REJECTED},
    ModelLifecycleState.DEVELOPMENT: {ModelLifecycleState.INTERNAL_VALIDATION, ModelLifecycleState.REJECTED},
    ModelLifecycleState.INTERNAL_VALIDATION: {ModelLifecycleState.INDEPENDENT_VALIDATION, ModelLifecycleState.REJECTED},
    ModelLifecycleState.INDEPENDENT_VALIDATION: {ModelLifecycleState.APPROVED_FOR_PAPER_TRADING, ModelLifecycleState.REJECTED},
    ModelLifecycleState.APPROVED_FOR_PAPER_TRADING: {ModelLifecycleState.PAPER_MONITORING, ModelLifecycleState.RETIRED},
    ModelLifecycleState.PAPER_MONITORING: {ModelLifecycleState.RETIRED},
    ModelLifecycleState.RETIRED: set(),
    ModelLifecycleState.REJECTED: set(),
}


class DataIntegrityGateResult(BaseModel):
    track: TrackIdentity
    passed: bool
    checks: dict[str, bool]
    rejection_reasons: list[str] = Field(default_factory=list)


class StressScenarioResult(BaseModel):
    scenario_name: str
    cost_multiplier: float
    gross_return: float
    total_cost: float
    net_return: float
    survives_positive: bool
    is_placeholder_cost_model: bool = True


class GovernanceAuditEvent(BaseModel):
    event_id: str
    model_id: str
    timestamp: datetime
    from_state: str | None
    to_state: str
    approver: str
    rationale: str


class GovernedModelManifest(BaseModel):
    model_id: str
    track: TrackIdentity
    model_name: str
    dataset_version: str
    feature_version: str
    target_definition: str
    training_period: str
    validation_period: str
    hyperparameters: dict[str, Any] = Field(default_factory=dict)
    cost_assumptions: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
    state: ModelLifecycleState = ModelLifecycleState.RESEARCH
    audit_history: list[GovernanceAuditEvent] = Field(default_factory=list)


class ValidationReport(BaseModel):
    report_id: str
    track: TrackIdentity
    entity_id: str
    generated_at: datetime
    software_correctness: str
    statistical_validity: str
    oos_predictive_evidence: str
    net_trading_performance: str
    paper_trading_readiness: str
    details: dict[str, Any] = Field(default_factory=dict)
