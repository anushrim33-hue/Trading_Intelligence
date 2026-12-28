"""Typed schemas for Track B intraday risk management (independent of Track A)."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class KillSwitchState(StrEnum):
    """Capital protection kill-switch states."""

    ACTIVE = "ACTIVE"
    WARNING = "WARNING"
    HALTED = "HALTED"
    MANUAL_RESET_REQUIRED = "MANUAL_RESET_REQUIRED"


class IntradaySizingMethod(StrEnum):
    """Six independent intraday position sizing methods."""

    FIXED_FRACTIONAL_RISK = "fixed_fractional_risk"
    ATR_BASED = "atr_based"
    VOLATILITY_TARGETED = "volatility_targeted"
    EQUAL_RISK = "equal_risk"
    RISK_BUDGET = "risk_budget"
    LIQUIDITY_CONSTRAINED = "liquidity_constrained"


class RiskCheckDecision(BaseModel):
    """Outcome of a single deterministic intraday risk rule."""

    rule_id: str
    scope: str  # volatility, liquidity, position, portfolio, drawdown, session
    passed: bool
    is_hard_veto: bool = True
    observed_value: float | None = None
    limit_value: float | None = None
    reason: str


class SizingDecision(BaseModel):
    """Auditable position sizing result."""

    symbol: str
    method: IntradaySizingMethod
    approved: bool
    quantity: int = Field(ge=0)
    notional: float = Field(ge=0.0)
    risk_amount: float = Field(ge=0.0)
    explanation: str
    rejection_reason: str | None = None


class RiskAuditEvent(BaseModel):
    """Immutable append-only audit log entry."""

    event_id: str
    timestamp: datetime
    event_type: str
    state_before: str | None = None
    state_after: str | None = None
    trigger: str
    details: dict[str, Any] = Field(default_factory=dict)
