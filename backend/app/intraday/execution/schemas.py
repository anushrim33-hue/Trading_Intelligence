"""Typed schemas for Track B intraday execution simulation (no live broker)."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class OrderType(StrEnum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderStatus(StrEnum):
    SUBMITTED = "SUBMITTED"
    ACCEPTED = "ACCEPTED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class IntradayAction(StrEnum):
    ENTER = "ENTER"
    HOLD = "HOLD"
    ADD = "ADD"
    REDUCE = "REDUCE"
    EXIT = "EXIT"
    SKIP = "SKIP"


class IntradayCostConfig(BaseModel):
    """Versioned configurable intraday equity fee placeholders (verify externally)."""

    config_version: str = "2026.1-intraday-placeholder"
    effective_date: str = "2026-01-01"
    brokerage_bps: float = 3.0
    stt_sell_bps: float = 2.5  # intraday equity sell-side placeholder
    exchange_txn_bps: float = 0.30
    sebi_charge_bps: float = 0.01
    gst_rate: float = 0.18
    stamp_duty_buy_bps: float = 0.30
    base_slippage_bps: float = 3.0
    impact_coeff: float = 10.0  # bps * sqrt(participation)


class SimulatedOrder(BaseModel):
    order_id: str
    symbol: str
    side: str  # "buy" or "sell"
    order_type: OrderType
    quantity: int = Field(gt=0)
    limit_price: float | None = None
    horizon_minutes: int = 15
    strategy_id: str = "intraday_alpha"
    entry_reason: str = ""
    status: OrderStatus = OrderStatus.SUBMITTED
    filled_quantity: int = 0
    avg_fill_price: float | None = None
    slippage_cost: float = 0.0
    market_impact_cost: float = 0.0
    transaction_cost: float = 0.0
    rejection_reason: str | None = None

    @property
    def remaining_quantity(self) -> int:
        return max(0, self.quantity - self.filled_quantity)


class IntradayLifecycleDecision(BaseModel):
    symbol: str
    action: IntradayAction
    trigger_rule: str
    hard_risk_override: bool = False
    reason: str
