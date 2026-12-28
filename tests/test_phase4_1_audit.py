"""Phase 4.1 technical audit tests: accounting reconciliation, singular cov, strategy lifecycle."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.positional.backtest.engine import run_positional_backtest
from app.positional.backtest.performance import compute_performance_summary
from app.positional.portfolio.costs import estimate_trade_cost
from app.positional.portfolio.entry_exit import decide_position_action
from app.positional.portfolio.optimizer import optimize_portfolio
from app.positional.portfolio.schemas import (
    DecisionAction,
    OptimizerObjective,
    PortfolioConstraints,
    TransactionCostConfig,
)
from app.positional.portfolio.strategies import DEFAULT_STRATEGY_REGISTRY


def test_backtest_exact_accounting_reconciliation_with_dividend_and_costs() -> None:
    """Independently reconcile:
    initial_capital + realized_pnl + unrealized_pnl + dividends - total_costs == ending_equity
    """
    dates = pd.bdate_range("2025-01-01", periods=5, tz="UTC")
    prices = pd.DataFrame(
        {
            "symbol": ["AAA"] * 5,
            "timestamp": dates,
            "close": [100.0, 100.0, 110.0, 120.0, 125.0],
        }
    )
    ca = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "action_type": ["dividend"],
            "adjustment_factor": [2.0],  # Rs 2/share dividend on day 3
            "ex_date": [dates[3]],
        }
    )
    cost_cfg = TransactionCostConfig(
        brokerage_bps=10.0,
        stt_buy_bps=0.0,
        stt_sell_bps=0.0,
        exchange_txn_bps=0.0,
        gst_rate=0.0,
        sebi_charge_bps=0.0,
        stamp_duty_buy_bps=0.0,
        slippage_bps=0.0,
        market_impact_bps=0.0,
    )
    initial_capital = 10_000.0
    # Buy 50% on signal dates[0] -> executes dates[1] @ 100.0
    # Exit to 0% on signal dates[3] -> executes dates[4] @ 125.0
    targets = {dates[0]: {"AAA": 0.5}, dates[3]: {"AAA": 0.0}}

    bt = run_positional_backtest(
        prices,
        targets,
        initial_capital=initial_capital,
        cost_config=cost_cfg,
        corporate_actions_df=ca,
    )
    buy_trade = bt.trades.loc[bt.trades["side"] == "buy"].iloc[0]
    sell_trade = bt.trades.loc[bt.trades["side"] == "sell"].iloc[0]

    qty = float(buy_trade["quantity"])
    buy_notional = float(buy_trade["notional"])
    sell_notional = float(sell_trade["notional"])
    realized_pnl = sell_notional - buy_notional
    dividends = qty * 2.0
    total_costs = float(bt.total_costs)
    ending_equity = float(bt.equity_curve.iloc[-1]["equity"])

    expected_ending = initial_capital + realized_pnl + dividends - total_costs
    assert ending_equity == pytest.approx(expected_ending, abs=0.05)
    assert float(bt.equity_curve["cash"].min()) >= 0.0

    perf = compute_performance_summary(
        bt.equity_curve, bt.trades, total_costs=bt.total_costs, total_turnover=bt.total_turnover
    )
    assert perf["win_rate"] is not None
    assert perf["avg_gain"] is not None


def test_optimizer_handles_singular_covariance_and_tight_caps() -> None:
    # Singular perfectly correlated covariance matrix
    cov = pd.DataFrame(
        [[0.04, 0.04, 0.04], [0.04, 0.04, 0.04], [0.04, 0.04, 0.04]],
        index=["A", "B", "C"],
        columns=["A", "B", "C"],
    )
    constraints = PortfolioConstraints(
        max_single_stock_weight=0.25,  # 3 * 0.25 = 0.75 < max_gross 0.95
        max_gross_exposure=0.95,
        min_cash_reserve=0.05,
    )
    res = optimize_portfolio(
        ["A", "B", "C"],
        cov,
        objective=OptimizerObjective.RISK_PARITY,
        constraints=constraints,
    )
    assert res.constraint_violations == []
    assert all(w <= 0.25 + 1e-6 for w in res.weights.values())
    assert sum(res.weights.values()) <= 0.75 + 1e-5
    assert np.isfinite(res.estimated_volatility or np.nan)


def test_entry_exit_full_lifecycle_add_hold_reduce_reentry_cooldown() -> None:
    # ADD
    d_add = decide_position_action(
        symbol="INFY", decision_timestamp="2025-01-02", strategy_id="STRAT_CS_MOM",
        current_weight=0.04, target_weight=0.08, prediction_score=1.0, ev_net=0.01,
        hard_risk_veto=False, liquidity_ok=True, rebalance_band=0.01,
    )
    assert d_add.action == DecisionAction.ADD

    # HOLD
    d_hold = decide_position_action(
        symbol="INFY", decision_timestamp="2025-01-02", strategy_id="STRAT_CS_MOM",
        current_weight=0.05, target_weight=0.055, prediction_score=0.8, ev_net=0.01,
        hard_risk_veto=False, liquidity_ok=True, rebalance_band=0.01,
    )
    assert d_hold.action == DecisionAction.HOLD

    # REDUCE
    d_red = decide_position_action(
        symbol="INFY", decision_timestamp="2025-01-02", strategy_id="STRAT_CS_MOM",
        current_weight=0.08, target_weight=0.04, prediction_score=0.5, ev_net=0.01,
        hard_risk_veto=False, liquidity_ok=True, rebalance_band=0.01,
    )
    assert d_red.action == DecisionAction.REDUCE

    # Re-entry blocked during cooldown
    d_cool = decide_position_action(
        symbol="INFY", decision_timestamp="2025-01-02", strategy_id="STRAT_CS_MOM",
        current_weight=0.0, target_weight=0.05, prediction_score=1.2, ev_net=0.02,
        hard_risk_veto=False, liquidity_ok=True, was_recently_exited=True, reentry_cooldown_ok=False,
    )
    assert d_cool.action == DecisionAction.SKIP
    assert "REENTRY_COOLDOWN_ACTIVE" in d_cool.explanation_codes


def test_strategies_have_distinct_ids_and_required_features() -> None:
    specs = DEFAULT_STRATEGY_REGISTRY.all()
    assert len({s.strategy_id for s in specs}) == 7
    assert len({s.required_features for s in specs}) == 7


def test_cost_model_rejects_negative_notional_and_invalid_side() -> None:
    with pytest.raises(ValueError):
        estimate_trade_cost(-100.0, "buy")
    with pytest.raises(ValueError):
        estimate_trade_cost(100.0, "short")
