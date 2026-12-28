"""Typed schemas for the Track A Positional 50-Factor Intelligence Engine."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

import pandas as pd
from pydantic import BaseModel, Field

REGISTRY_VERSION = "1.0.0-phase2"
FORMULA_VERSION = "1.0.0-proposed"


class FactorCategory(StrEnum):
    """Approved five scoring categories plus separate zero-weight control gates."""

    FUNDAMENTAL = "F"  # 25% — Fundamental Value and Quality (Factors 2–15)
    MOMENTUM = "M"  # 30% — Price Trend and Momentum (Factors 16–23)
    RISK_ACTIVITY = "L"  # 20% — Risk-adjusted Strength and Market Activity (Factors 24–37)
    EVENTS = "E"  # 10% — Earnings and Information Events (Factors 38–40)
    MACRO = "G"  # 15% — Macro Regime and Market Opportunity (Factors 41–45)
    CONTROL_GATE = "GATE"  # 0% — Separate risk/integrity/validation gates (Factors 1, 46–50)


CATEGORY_WEIGHTS: dict[FactorCategory, float] = {
    FactorCategory.FUNDAMENTAL: 0.25,
    FactorCategory.MOMENTUM: 0.30,
    FactorCategory.RISK_ACTIVITY: 0.20,
    FactorCategory.EVENTS: 0.10,
    FactorCategory.MACRO: 0.15,
    FactorCategory.CONTROL_GATE: 0.00,
}

CATEGORY_NAMES: dict[FactorCategory, str] = {
    FactorCategory.FUNDAMENTAL: "Fundamental Value and Quality",
    FactorCategory.MOMENTUM: "Price Trend and Momentum",
    FactorCategory.RISK_ACTIVITY: "Risk-adjusted Strength and Market Activity",
    FactorCategory.EVENTS: "Earnings and Information Events",
    FactorCategory.MACRO: "Macro Regime and Market Opportunity",
    FactorCategory.CONTROL_GATE: "Control and Validation Gates",
}


class FactorDirection(StrEnum):
    """Economic direction of a factor prior to cross-sectional scoring."""

    HIGHER_IS_BETTER = "higher_is_better"
    LOWER_IS_BETTER = "lower_is_better"
    NEUTRAL = "neutral"
    GATE = "gate"


class CalculationStatus(StrEnum):
    """Execution outcome status for a factor calculation."""

    COMPUTED = "COMPUTED"
    NOT_AVAILABLE = "NOT_AVAILABLE"
    INSUFFICIENT_HISTORY = "INSUFFICIENT_HISTORY"
    GATE_EVALUATED = "GATE_EVALUATED"
    DEFERRED_LATER_PHASE = "DEFERRED_LATER_PHASE"


class ApprovalStatus(StrEnum):
    """Tracks approval status independently for identity/weight vs formula."""

    APPROVED = "approved"
    APPROVED_STRUCTURE = "approved_structure"
    PROPOSED_PENDING_REVIEW = "proposed_pending_review"


class MissingDataPolicy(StrEnum):
    """Explicit handling policy when inputs for a factor are missing."""

    PRESERVE_NAN = "preserve_nan"
    MARK_NOT_AVAILABLE = "mark_not_available"
    FAIL_GATE = "fail_gate"


class FactorDefinition(BaseModel):
    """Complete registry entry for a single positional factor."""

    factor_id: str
    factor_number: int = Field(ge=1, le=50)
    factor_name: str
    category: FactorCategory
    weight: float = Field(ge=0.0, le=1.0)
    formula_summary: str
    required_datasets: tuple[str, ...]
    required_columns: tuple[str, ...]
    lookback_period: str
    calculation_frequency: str = "daily"
    direction: FactorDirection
    sector_relative: bool = False
    availability_requirement: str = "available_at <= observation_date"
    missing_data_policy: MissingDataPolicy = MissingDataPolicy.PRESERVE_NAN
    is_specialist: bool = False
    calculation_status: CalculationStatus = CalculationStatus.COMPUTED
    formula_version: str = FORMULA_VERSION
    identity_weight_approval: ApprovalStatus = ApprovalStatus.APPROVED
    formula_approval: ApprovalStatus = ApprovalStatus.PROPOSED_PENDING_REVIEW
    gate_type: str | None = None
    caveat: str | None = None


class FactorResult(BaseModel):
    """Container returned by each factor calculation function."""

    model_config = {"arbitrary_types_allowed": True}

    factor_id: str
    status: CalculationStatus
    data: pd.DataFrame
    reason: str | None = None
    formula_version: str = FORMULA_VERSION
    is_synthetic_warning: bool = False


class NormalizationMetadata(BaseModel):
    """Lineage metadata emitted by cross-sectional robust normalization."""

    factor_id: str
    observation_date: str
    universe_size: int
    non_null_count: int
    missing_count: int
    missing_pct: float
    sector_relative: bool
    direction_reversed: bool
    zero_mad_groups: list[str] = Field(default_factory=list)


class ScoreStatus(StrEnum):
    """Confidence/completeness classification for a composite score."""

    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    BLOCKED_LOW_COVERAGE = "BLOCKED_LOW_COVERAGE"
    BLOCKED_HARD_GATE = "BLOCKED_HARD_GATE"


class GateOutcome(StrEnum):
    """Outcome of an individual control gate."""

    PASS = "PASS"
    FAIL = "FAIL"
    NOT_EVALUATED = "NOT_EVALUATED"
    DEFERRED = "DEFERRED"


class ControlGateResult(BaseModel):
    """Result for a single hard or advisory control gate."""

    gate_id: str
    gate_name: str
    is_hard_gate: bool
    outcome: GateOutcome
    value: float | None = None
    threshold: str
    reason: str
    related_factor_ids: tuple[str, ...] = ()


class FactorContributionRow(BaseModel):
    """Traceable per-factor row inside a symbol score explanation."""

    factor_id: str
    factor_name: str
    category: FactorCategory
    raw_value: float | None
    normalized_z: float | None
    original_weight: float
    weighted_contribution: float | None
    status: CalculationStatus
    caveat: str | None = None


class ScoreExplanation(BaseModel):
    """Full traceable explanation of a symbol's positional score on one date."""

    symbol: str
    observation_date: str
    composite_score: float | None
    category_scores: dict[str, float | None]
    coverage_pct: float
    score_status: ScoreStatus
    hard_gate_passed: bool
    failed_gates: list[str]
    missing_factors: list[str]
    factor_details: list[FactorContributionRow]
    gate_results: list[ControlGateResult]
    data_quality_status: str
    registry_version: str = REGISTRY_VERSION
    formula_version: str = FORMULA_VERSION
    source_lineage: dict[str, Any] = Field(default_factory=dict)
