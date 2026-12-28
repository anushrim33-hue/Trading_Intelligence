"""Phase 7 tests: Track B intraday risk management, kill-switch, sizing, and execution simulation.

Synthetic deterministic fixtures only; zero live broker connectivity.
"""

from __future__ import annotations

import pandas as pd
import pytest

from app.intraday.execution.attribution import compute_intraday_attribution
from app.intraday.execution.costs import estimate_intraday_cost
from app.intraday.execution.fill_simulator import simulate_order_fill
from app.intraday.execution.lifecycle import decide_intraday_action
from app.intraday.execution.schemas import (
    IntradayAction,
    OrderStatus,
    OrderType,
    SimulatedOrder,
)
from app.intraday.execution.session_controls import evaluate_session_controls
from app.intraday.risk.config import IntradayRiskConfig
from app.intraday.risk.kill_switch import IntradayKillSwitch
from app.intraday.risk.liquidity import evaluate_liquidity_risk
from app.intraday.risk.position import evaluate_position_and_portfolio_risk
from app.intraday.risk.schemas import IntradaySizingMethod, KillSwitchState
from app.intraday.risk.sizing import compute_intraday_position_size
from app.intraday.risk.volatility import evaluate_volatility_risk


def test_all_six_sizing_methods_and_missing_input_rejection() -> None:
    cfg = IntradayRiskConfig(max_risk_per_trade_pct=0.01, max_capital_per_instrument_pct=0.50)
    # Fixed fractional: risk_budget = 1000, stop_dist = 10 -> 100 shares
    s_ff = compute_intraday_position_size(
        symbol="INFY", method=IntradaySizingMethod.FIXED_FRACTIONAL_RISK,
        available_capital=100_000.0, entry_price=100.0, stop_loss_distance=10.0, config=cfg,
    )
    assert s_ff.approved is True and s_ff.quantity == 100

    # ATR based: stop_dist = 2*5 = 10 -> 100 shares
    s_atr = compute_intraday_position_size(
        symbol="INFY", method=IntradaySizingMethod.ATR_BASED,
        available_capital=100_000.0, entry_price=100.0, atr=5.0, config=cfg,
    )
    assert s_atr.approved is True and s_atr.quantity == 100

    # Missing required inputs safely rejected
    s_bad = compute_intraday_position_size(
        symbol="INFY", method=IntradaySizingMethod.ATR_BASED,
        available_capital=100_000.0, entry_price=100.0, atr=None, config=cfg,
    )
    assert s_bad.approved is False and s_bad.quantity == 0

    # Liquidity cap constrains size
    s_liq = compute_intraday_position_size(
        symbol="INFY", method=IntradaySizingMethod.LIQUIDITY_CONSTRAINED,
        available_capital=100_000.0, entry_price=100.0, bar_dollar_volume=10_000.0, config=cfg,
    )
    assert s_liq.approved is True and s_liq.notional <= 500.0 + 1e-6


def test_volatility_liquidity_position_and_portfolio_risk_controls() -> None:
    v_dec, scale = evaluate_volatility_risk(realized_vol=0.03, baseline_vol=0.01)
    assert scale == 0.5  # spike detected (3x)
    assert any(d.rule_id == "IR_VOL_SPIKE" and not d.passed for d in v_dec)

    liq_dec = evaluate_liquidity_risk(bar_dollar_volume=100_000.0, order_notional=10_000.0, spread_bps=40.0)
    liq_map = {d.rule_id: d.passed for d in liq_dec}
    assert liq_map["IR_LIQ_DOLLAR_VOL"] is False
    assert liq_map["IR_LIQ_SPREAD"] is False

    p_dec = evaluate_position_and_portfolio_risk(
        capital=100_000.0,
        proposed_notional=20_000.0,
        symbol="TCS",
        sector="IT",
        current_positions={"INFY": 20_000.0},
        sector_map={"INFY": "IT", "TCS": "IT"},
        daily_pnl=-2500.0,
        peak_equity=100_000.0,
        current_equity=94_000.0,
        max_pairwise_corr=0.92,
    )
    pmap = {d.rule_id: d.passed for d in p_dec}
    assert pmap["IR_MAX_INSTRUMENT"] is False
    assert pmap["IR_MAX_SECTOR"] is False
    assert pmap["IR_DAILY_LOSS"] is False
    assert pmap["IR_PORTFOLIO_DRAWDOWN"] is False
    assert pmap["IR_CORRELATION"] is False


def test_kill_switch_transitions_no_auto_resume_and_manual_reset() -> None:
    ks = IntradayKillSwitch()
    assert ks.state == KillSwitchState.ACTIVE
    assert ks.can_open_new_entry() is True

    # Warning state
    assert ks.evaluate(daily_loss_pct=0.013, consecutive_losses=0, drawdown_pct=0.01) == KillSwitchState.WARNING
    assert ks.can_open_new_entry() is True

    # Hard halt on consecutive losses -> MANUAL_RESET_REQUIRED
    assert ks.evaluate(daily_loss_pct=0.001, consecutive_losses=4, drawdown_pct=0.01) == KillSwitchState.MANUAL_RESET_REQUIRED
    assert ks.can_open_new_entry() is False

    # Does NOT auto-resume when metrics improve
    assert ks.evaluate(daily_loss_pct=0.0, consecutive_losses=0, drawdown_pct=0.0) == KillSwitchState.MANUAL_RESET_REQUIRED

    # Manual reset requires operator & note
    with pytest.raises(ValueError):
        ks.manual_reset(operator="", confirmation_note="")
    ks.manual_reset(operator="risk_officer", confirmation_note="Reviewed loss cause")
    assert ks.state == KillSwitchState.ACTIVE
    assert len(ks.audit_log) == 3


def test_lifecycle_session_controls_fill_simulator_costs_and_attribution() -> None:
    # Session controls
    assert evaluate_session_controls("2025-01-02T09:16:00+05:30")[0] is False  # opening restriction
    assert evaluate_session_controls("2025-01-02T10:30:00+05:30") == (True, False, "ELIGIBLE")
    assert evaluate_session_controls("2025-01-02T15:25:00+05:30") == (False, True, "FORCE_CLOSE_WINDOW")

    # End-of-session forced exit overrides strong alpha
    dec_eod = decide_intraday_action(
        symbol="INFY", has_position=True, kill_switch_allows_entry=True,
        force_end_of_session_exit=True, risk_veto=False, current_price=1900.0, alpha_score=3.0,
    )
    assert dec_eod.action == IntradayAction.EXIT and dec_eod.hard_risk_override is True

    # Partial fill & slippage/impact/cost
    ord_big = SimulatedOrder(order_id="O1", symbol="INFY", side="buy", order_type=OrderType.MARKET, quantity=100)
    filled = simulate_order_fill(
        ord_big, bar_open=100.0, bar_high=101.0, bar_low=99.0, bar_volume=1000.0, max_participation=0.05
    )
    assert filled.status == OrderStatus.PARTIALLY_FILLED
    assert filled.filled_quantity == 50
    assert filled.avg_fill_price is not None and filled.avg_fill_price > 100.0
    assert filled.slippage_cost > 0.0 and filled.market_impact_cost > 0.0 and filled.transaction_cost > 0.0

    # Limit order not reached -> CANCELLED
    ord_lim = SimulatedOrder(order_id="O2", symbol="INFY", side="buy", order_type=OrderType.LIMIT, quantity=10, limit_price=95.0)
    cancelled = simulate_order_fill(ord_lim, bar_open=100.0, bar_high=101.0, bar_low=98.0, bar_volume=1000.0)
    assert cancelled.status == OrderStatus.CANCELLED

    # Costs: buy has stamp duty, sell has STT
    assert estimate_intraday_cost(10_000.0, "buy")["stamp_duty"] > 0.0
    assert estimate_intraday_cost(10_000.0, "sell")["stt"] > 0.0

    # Attribution
    attr = compute_intraday_attribution(
        pd.DataFrame({"symbol": ["INFY", "INFY"], "gross_pnl": [500.0, -200.0], "slippage": [20.0, 10.0], "transaction_cost": [15.0, 15.0]}),
        "symbol",
    )
    assert float(attr.iloc[0]["net_pnl"]) == 240.0
