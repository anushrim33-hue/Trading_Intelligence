"""Typed schemas for Phase 4 positional strategies, portfolio construction, risk, and costs."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class MarketRegime(StrEnum):
    """Macro/market regime states for strategy eligibility."""

    BULL_LOW_VOL = "bull_low_vol"
    BULL_HIGH_VOL = "bull_high_vol"
    SIDEWAYS = "sideways"
    BEAR_HIGH_VOL = "bear_high_vol"
    UNKNOWN = "unknown"


class DecisionAction(StrEnum):
    """Deterministic position lifecycle actions."""

    ENTER = "ENTER"
    ADD = "ADD"
    HOLD = "HOLD"
    REDUCE = "REDUCE"
    EXIT = "EXIT"
    SKIP = "SKIP"


class RebalanceFrequency(StrEnum):
    """Supported rebalancing cadences."""

    WEEKLY = "weekly"
    MONTHLY = "monthly"
    THRESHOLD = "threshold"
    RISK_TRIGGERED = "risk_triggered"


class SizingMethod(StrEnum):
    """Supported position sizing methods."""

    EQUAL_WEIGHT = "equal_weight"
    INVERSE_VOLATILITY = "inverse_volatility"
    VOLATILITY_TARGETED = "volatility_targeted"
    RISK_BUDGET = "risk_budget"
    CONSTRAINED_OPTIMIZER = "constrained_optimizer"


class OptimizerObjective(StrEnum):
    """Supported portfolio optimization objectives."""

    MEAN_VARIANCE = "mean_variance"
    MIN_VARIANCE = "min_variance"
    RISK_PARITY = "risk_parity"
    MAX_DIVERSIFICATION = "max_diversification"
    RETURN_RISK_PENALTY = "return_risk_penalty"


class StrategySpec(BaseModel):
    """Declarative specification for an independent positional strategy."""

    strategy_id: str
    name: str
    version: str = "1.0.0"
    enabled: bool = True
    required_features: tuple[str, ...]
    allowed_regimes: tuple[MarketRegime, ...]
    holding_period_days: int = Field(default=20, ge=1)
    rebalance_frequency: RebalanceFrequency = RebalanceFrequency.MONTHLY
    entry_threshold: float = 0.0
    exit_threshold: float = -0.25
    min_coverage_pct: float = 60.0
    max_single_weight: float = 0.10
    parameters: dict[str, Any] = Field(default_factory=dict)
    explanation_code: str


class StrategyEligibilityResult(BaseModel):
    """Outcome of evaluating one strategy against current market/prediction context."""

    strategy_id: str
    enabled: bool
    eligible: bool
    suitability_score: float = Field(ge=0.0, le=1.0)
    explanation: str
    rejection_reasons: list[str] = Field(default_factory=list)


class StockCandidate(BaseModel):
    """Auditable candidate produced by the stock selection engine."""

    symbol: str
    prediction_date: str
    sector: str = "UNKNOWN"
    strategy_id: str
    model_name: str | None = None
    expected_excess_return: float | None = None
    outperform_probability: float | None = None
    factor_score: float | None = None
    coverage_pct: float = 0.0
    hard_gate_passed: bool = True
    liquidity_ok: bool = True
    eligible: bool
    rank: int | None = None
    rejection_reasons: list[str] = Field(default_factory=list)
    source_strategies: list[str] = Field(default_factory=list)


class TradeDecision(BaseModel):
    """Deterministic entry/exit/rebalance decision with full audit context."""

    symbol: str
    decision_timestamp: str
    action: DecisionAction
    strategy_id: str
    reference_price: float | None = None
    execution_timing: str = "next_session_close"
    triggering_rule: str
    thresholds: dict[str, Any] = Field(default_factory=dict)
    supporting_prediction: float | None = None
    supporting_ev_net: float | None = None
    risk_checks_passed: bool = True
    explanation_codes: list[str] = Field(default_factory=list)
    target_weight: float | None = None
    estimated_cost: float | None = None


class PortfolioConstraints(BaseModel):
    """Hard portfolio construction and exposure constraints."""

    max_single_stock_weight: float = Field(default=0.10, gt=0.0, le=1.0)
    max_sector_weight: float = Field(default=0.30, gt=0.0, le=1.0)
    max_gross_exposure: float = Field(default=1.00, gt=0.0, le=1.0)
    min_cash_reserve: float = Field(default=0.05, ge=0.0, lt=1.0)
    min_position_size: float = Field(default=0.01, ge=0.0, le=1.0)
    max_turnover: float = Field(default=0.50, gt=0.0, le=2.0)
    max_adv_participation: float = Field(default=0.05, gt=0.0, le=1.0)
    target_portfolio_vol: float = Field(default=0.15, gt=0.0)


class OptimizationResult(BaseModel):
    """Output of the modular portfolio optimizer."""

    objective: OptimizerObjective
    weights: dict[str, float]
    expected_return: float | None = None
    estimated_volatility: float | None = None
    risk_contributions: dict[str, float] = Field(default_factory=dict)
    constraint_violations: list[str] = Field(default_factory=list)
    solver_status: str
    fallback_used: bool = False
    explanation: str


class RiskEvent(BaseModel):
    """Independent deterministic risk check event."""

    event_id: str
    scope: str  # "position" or "portfolio"
    rule_name: str
    symbol: str | None = None
    severity: str  # "hard_veto" or "research_alert"
    instruction_type: str  # "execution_instruction" or "research_alert"
    observed_value: float | None = None
    threshold: float | None = None
    message: str


class TransactionCostConfig(BaseModel):
    """Versioned, configurable Indian equity fee assumptions (no hardcoded live schedules)."""

    config_version: str = "2026.1-configurable-template"
    effective_date: str = "2026-01-01"
    source_note: str = "Configurable research placeholder; verify against active broker/NSE fee schedule."
    brokerage_bps: float = 2.0
    stt_buy_bps: float = 10.0  # delivery placeholder
    stt_sell_bps: float = 10.0
    exchange_txn_bps: float = 0.30
    gst_rate: float = 0.18  # applied to brokerage + exchange + sebi
    sebi_charge_bps: float = 0.01
    stamp_duty_buy_bps: float = 1.50
    slippage_bps: float = 5.0
    market_impact_bps: float = 3.0


class CostBreakdown(BaseModel):
    """Itemized transaction cost breakdown for a single trade or rebalance."""

    notional: float
    side: str
    brokerage: float
    stt: float
    exchange_charges: float
    sebi_charges: float
    gst: float
    stamp_duty: float
    slippage: float
    market_impact: float
    total_cost: float
    total_cost_bps: float
