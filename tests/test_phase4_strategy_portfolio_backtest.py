"""Phase 4 tests: strategies, selection, entry/exit, sizing, optimizer, risk, costs, backtest.

All fixtures are synthetic test data only. No real market performance is claimed.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.positional.backtest.attribution import compute_pnl_attribution
from app.positional.backtest.comparison import compare_strategies
from app.positional.backtest.engine import run_positional_backtest
from app.positional.backtest.performance import compute_performance_summary
from app.positional.portfolio.costs import (
    compute_breakeven_cost_bps,
    estimate_round_trip_cost_rate,
    estimate_trade_cost,
)
from app.positional.portfolio.entry_exit import decide_position_action
from app.positional.portfolio.optimizer import optimize_portfolio
from app.positional.portfolio.rebalancing import should_rebalance
from app.positional.portfolio.risk import (
    compute_historical_cvar,
    evaluate_portfolio_risk,
    evaluate_position_risk,
)
from app.positional.portfolio.schemas import (
    DecisionAction,
    MarketRegime,
    OptimizerObjective,
    PortfolioConstraints,
    RebalanceFrequency,
    SizingMethod,
    StockCandidate,
)
from app.positional.portfolio.selector import StrategySelectionEngine
from app.positional.portfolio.sizing import compute_position_sizes
from app.positional.portfolio.stock_selection import select_stock_candidates
from app.positional.portfolio.strategies import DEFAULT_STRATEGY_REGISTRY


def test_strategy_registry_and_selector_regime_filtering() -> None:
    assert len(DEFAULT_STRATEGY_REGISTRY.all()) == 7
    selector = StrategySelectionEngine()
    res = selector.evaluate_all(
        market_regime=MarketRegime.BEAR_HIGH_VOL,
        avg_expected_excess_return=0.02,
        prediction_confidence=0.7,
        factor_coverage_pct=85.0,
        liquidity_ok=True,
        risk_ok=True,
        estimated_round_trip_cost=0.005,
    )
    by_id = {r.strategy_id: r for r in res}
    assert by_id["STRAT_CS_MOM"].eligible is False
    assert "REGIME_INCOMPATIBLE:bear_high_vol" in by_id["STRAT_CS_MOM"].rejection_reasons
    assert by_id["STRAT_QUALITY_VALUE"].eligible is True
    assert by_id["STRAT_REGIME_ADAPTIVE"].eligible is True


def test_stock_selection_deduplication_and_sector_cap() -> None:
    cands = [
        StockCandidate(symbol="A", prediction_date="2025-01-02", sector="IT", strategy_id="S1", expected_excess_return=0.03, factor_score=1.2, coverage_pct=90.0, eligible=True),
        StockCandidate(symbol="A", prediction_date="2025-01-02", sector="IT", strategy_id="S2", expected_excess_return=0.05, factor_score=1.5, coverage_pct=90.0, eligible=True),
        StockCandidate(symbol="B", prediction_date="2025-01-02", sector="IT", strategy_id="S1", expected_excess_return=0.02, factor_score=1.0, coverage_pct=90.0, eligible=True),
        StockCandidate(symbol="C", prediction_date="2025-01-02", sector="BANK", strategy_id="S1", expected_excess_return=0.01, factor_score=0.8, coverage_pct=40.0, eligible=True),
    ]
    selected, rejected = select_stock_candidates(cands, min_coverage_pct=60.0, max_per_sector=1)
    assert [c.symbol for c in selected] == ["A"]
    assert selected[0].source_strategies == ["S1", "S2"]
    rej_by_sym = {c.symbol: c.rejection_reasons for c in rejected}
    assert "SECTOR_CAP_REACHED" in rej_by_sym["B"]
    assert "BELOW_MIN_COVERAGE" in rej_by_sym["C"]


def test_entry_exit_no_auto_buy_and_hard_risk_veto() -> None:
    # Positive prediction alone with non-positive EV_net -> SKIP
    d_skip = decide_position_action(
        symbol="INFY",
        decision_timestamp="2025-01-02",
        strategy_id="STRAT_CS_MOM",
        current_weight=0.0,
        target_weight=0.05,
        prediction_score=1.5,
        ev_net=-0.001,
        hard_risk_veto=False,
        liquidity_ok=True,
    )
    assert d_skip.action == DecisionAction.SKIP
    assert d_skip.execution_timing == "next_session_close"

    # Hard risk veto forces EXIT on existing position regardless of high score
    d_veto = decide_position_action(
        symbol="INFY",
        decision_timestamp="2025-01-02",
        strategy_id="STRAT_CS_MOM",
        current_weight=0.05,
        target_weight=0.08,
        prediction_score=2.5,
        ev_net=0.05,
        hard_risk_veto=True,
        liquidity_ok=True,
    )
    assert d_veto.action == DecisionAction.EXIT
    assert d_veto.risk_checks_passed is False


def test_position_sizing_and_constraints_and_optimizer() -> None:
    constraints = PortfolioConstraints(
        max_single_stock_weight=0.40,
        max_sector_weight=0.50,
        max_gross_exposure=0.95,
        min_cash_reserve=0.05,
        min_position_size=0.05,
    )
    vols = {"A": 0.15, "B": 0.30, "C": 0.20}
    sectors = {"A": "IT", "B": "IT", "C": "BANK"}

    ew = compute_position_sizes(["A", "B", "C"], SizingMethod.EQUAL_WEIGHT, constraints, sector_map=sectors)
    assert sum(ew.values()) <= 0.95 + 1e-6
    assert ew["A"] + ew["B"] <= 0.50 + 1e-6  # sector cap respected

    iv = compute_position_sizes(["A", "B", "C"], SizingMethod.INVERSE_VOLATILITY, constraints, volatilities=vols)
    assert iv["A"] > iv["B"]

    # Optimizer across all 5 objectives
    cov = pd.DataFrame(
        [[0.04, 0.01, 0.005], [0.01, 0.09, 0.01], [0.005, 0.01, 0.05]],
        index=["A", "B", "C"],
        columns=["A", "B", "C"],
    )
    mu = {"A": 0.12, "B": 0.10, "C": 0.08}
    for obj in OptimizerObjective:
        res = optimize_portfolio(["A", "B", "C"], cov, objective=obj, expected_returns=mu, constraints=constraints)
        assert res.weights
        assert res.constraint_violations == []
        assert res.estimated_volatility is not None and res.estimated_volatility > 0


def test_risk_controls_stops_concentration_and_cvar() -> None:
    pos_events = evaluate_position_risk(
        symbol="XYZ",
        entry_price=100.0,
        current_price=85.0,
        peak_price=110.0,
        current_weight=0.12,
        volatility_daily=0.02,
    )
    names = {e.rule_name for e in pos_events}
    assert "STOP_LOSS" in names
    assert "TRAILING_STOP" in names
    assert "MAX_POSITION_EXPOSURE" in names

    # Portfolio concentration & CVaR
    bad_rets = pd.Series([-0.08, -0.07, -0.06, -0.05, 0.01, 0.01, 0.02, 0.0, -0.04, -0.03, 0.01, 0.0])
    assert (compute_historical_cvar(bad_rets, 0.05) or 0.0) > 0.05
    p_events = evaluate_portfolio_risk(
        weights={"A": 0.25, "B": 0.25},
        sector_map={"A": "IT", "B": "IT"},
        constraints=PortfolioConstraints(max_sector_weight=0.30),
        portfolio_returns=bad_rets,
    )
    p_names = {e.rule_name for e in p_events}
    assert "SECTOR_CONCENTRATION" in p_names
    assert "PORTFOLIO_CVAR_95" in p_names


def test_transaction_costs_rebalancing_backtest_corporate_actions_and_delisting() -> None:
    buy_cost = estimate_trade_cost(100_000.0, "buy")
    sell_cost = estimate_trade_cost(100_000.0, "sell")
    assert buy_cost.stamp_duty > 0.0 and sell_cost.stamp_duty == 0.0
    assert estimate_round_trip_cost_rate() > 0.0
    assert compute_breakeven_cost_bps(0.02, 1.0) == pytest.approx(200.0)

    # Rebalancing triggers
    d1 = pd.Timestamp("2025-01-31", tz="UTC")
    d2 = pd.Timestamp("2025-02-03", tz="UTC")
    assert should_rebalance(frequency=RebalanceFrequency.MONTHLY, current_date=d2, last_rebalance_date=d1, current_weights={}, target_weights={})[0] is True
    assert should_rebalance(frequency=RebalanceFrequency.THRESHOLD, current_date=d2, last_rebalance_date=d1, current_weights={"A": 0.1}, target_weights={"A": 0.2}, drift_threshold=0.05)[0] is True

    # Event-driven backtest verifying next-session execution (no same-close), split, dividend, delisting
    dates = pd.bdate_range("2025-01-01", periods=10, tz="UTC")
    rows = []
    for i, dt in enumerate(dates):
        rows.append({"symbol": "AAA", "timestamp": dt, "close": 100.0 + i})
        if i < 7:
            rows.append({"symbol": "DELIST", "timestamp": dt, "close": 50.0})
    prices = pd.DataFrame(rows)
    ca = pd.DataFrame(
        {
            "symbol": ["AAA", "AAA"],
            "action_type": ["split", "dividend"],
            "adjustment_factor": [2.0, 1.0],
            "ex_date": [dates[3], dates[4]],
        }
    )
    targets = {dates[0]: {"AAA": 0.5, "DELIST": 0.4}}

    bt = run_positional_backtest(
        prices,
        targets,
        initial_capital=100_000.0,
        corporate_actions_df=ca,
        delisted_dates={"DELIST": dates[7]},
    )
    # Signal generated on dates[0] MUST execute on dates[1] (next session close, NOT same close)
    assert not bt.trades.empty
    assert pd.Timestamp(bt.trades.iloc[0]["execution_date"]) == dates[1]
    assert pd.Timestamp(bt.trades.iloc[0]["signal_date"]) == dates[0]
    assert bt.total_costs > 0.0
    event_types = {e["type"] for e in bt.risk_events}
    assert "CORPORATE_ACTION_SPLIT" in event_types
    assert "CORPORATE_ACTION_DIVIDEND" in event_types
    assert "DELISTED_LIQUIDATION" in event_types

    perf = compute_performance_summary(
        bt.equity_curve, bt.trades, total_costs=bt.total_costs, total_turnover=bt.total_turnover
    )
    assert "total_return" in perf and "max_drawdown" in perf

    attr = compute_pnl_attribution(
        pd.DataFrame({"strategy": ["S1", "S1", "S2"], "pnl": [100.0, -30.0, 50.0]}),
        "strategy",
    )
    assert float(attr.loc[attr["strategy"] == "S1", "net_pnl"].iloc[0]) == 70.0

    comp = compare_strategies({"S1": perf, "S2": perf}, num_trials=6, observation_count=10)
    assert any("MULTIPLE_TESTING_RISK" in w for w in comp["warnings"])
    assert any("SHORT_HISTORY_WARNING" in w for w in comp["warnings"])
