"""Phase 7.1 technical audit regression tests: multi-fill reconciliation, duplicate guard, break-even."""

from __future__ import annotations

import pytest

from app.intraday.execution.fill_simulator import simulate_order_fill
from app.intraday.execution.lifecycle import decide_intraday_action
from app.intraday.execution.schemas import (
    IntradayAction,
    OrderStatus,
    OrderType,
    SimulatedOrder,
)
from app.intraday.risk.config import IntradayRiskConfig
from app.intraday.risk.schemas import IntradaySizingMethod
from app.intraday.risk.sizing import compute_intraday_position_size


def test_partial_multi_fill_reconciliation_and_terminal_order_guard() -> None:
    order = SimulatedOrder(
        order_id="ORD-100",
        symbol="INFY",
        side="buy",
        order_type=OrderType.MARKET,
        quantity=100,
    )
    # Bar 1 fills 40 shares (5% of 800)
    fill1 = simulate_order_fill(
        order, bar_open=100.0, bar_high=101.0, bar_low=99.5, bar_volume=800.0, max_participation=0.05
    )
    assert fill1.status == OrderStatus.PARTIALLY_FILLED
    assert fill1.filled_quantity == 40
    assert fill1.remaining_quantity == 60

    # Bar 2 fills remaining 60 shares
    fill2 = simulate_order_fill(
        fill1, bar_open=102.0, bar_high=103.0, bar_low=101.5, bar_volume=2000.0, max_participation=0.05
    )
    assert fill2.status == OrderStatus.FILLED
    assert fill2.filled_quantity == 100
    assert fill2.remaining_quantity == 0
    assert fill2.avg_fill_price is not None and 100.0 < fill2.avg_fill_price < 103.0
    assert fill2.slippage_cost > fill1.slippage_cost
    assert fill2.transaction_cost > fill1.transaction_cost

    # Attempting to fill a terminal FILLED order MUST raise ValueError (no duplicate fill)
    with pytest.raises(ValueError, match="terminal status"):
        simulate_order_fill(
            fill2, bar_open=103.0, bar_high=104.0, bar_low=102.0, bar_volume=2000.0
        )


def test_limit_order_price_improvement_when_bar_opens_below_buy_limit() -> None:
    lim = SimulatedOrder(
        order_id="LIM-1",
        symbol="TCS",
        side="buy",
        order_type=OrderType.LIMIT,
        quantity=10,
        limit_price=105.0,
    )
    filled = simulate_order_fill(
        lim, bar_open=100.0, bar_high=106.0, bar_low=99.0, bar_volume=1000.0, max_participation=0.10
    )
    assert filled.status == OrderStatus.FILLED
    # Reference price MUST be min(100.0, 105.0) = 100.0 (not 105.0)
    assert filled.avg_fill_price is not None and filled.avg_fill_price < 101.0


def test_break_even_stop_and_risk_budget_fraction_clamping() -> None:
    dec = decide_intraday_action(
        symbol="INFY",
        has_position=True,
        kill_switch_allows_entry=True,
        force_end_of_session_exit=False,
        risk_veto=False,
        current_price=100.0,
        entry_price=100.0,
        break_even_stop_active=True,
        alpha_score=2.0,
    )
    assert dec.action == IntradayAction.EXIT
    assert dec.trigger_rule == "BREAK_EVEN_STOP"
    assert dec.hard_risk_override is True

    # risk_budget_fraction > 1.0 MUST be clamped to 1.0 so risk never exceeds limit
    cfg = IntradayRiskConfig(max_risk_per_trade_pct=0.01, max_capital_per_instrument_pct=0.90)
    sized = compute_intraday_position_size(
        symbol="INFY",
        method=IntradaySizingMethod.FIXED_FRACTIONAL_RISK,
        available_capital=100_000.0,
        entry_price=100.0,
        stop_loss_distance=10.0,
        risk_budget_fraction=5.0,  # attempt to exceed 1.0
        config=cfg,
    )
    assert sized.approved is True
    assert sized.risk_amount <= 1_000.0 + 1e-6  # strictly <= 1% of 100,000
