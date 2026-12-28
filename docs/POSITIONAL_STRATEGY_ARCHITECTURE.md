# Positional Strategy Architecture (Phase 4 — Track A Only)

Research and paper-trading architecture built strictly on top of Phase 0–3. Zero intraday code and zero live broker connectivity.

## Modules
- `backend/app/positional/portfolio/schemas.py` — typed strategy, candidate, decision, constraint, optimizer, risk, and cost schemas
- `backend/app/positional/portfolio/strategies.py` — 7 independent pluggable strategies (`StrategyRegistry`)
- `backend/app/positional/portfolio/selector.py` — regime, confidence, coverage, risk, liquidity, and cost-aware strategy selector
- `backend/app/positional/portfolio/stock_selection.py` — ranking, deduplication, sector caps, and rejection audit
- `backend/app/positional/portfolio/entry_exit.py` — deterministic lifecycle engine (next-session close only)
- `backend/app/positional/portfolio/sizing.py` — 5 position sizing methods with constraint projection
- `backend/app/positional/portfolio/optimizer.py` — shrinkage-regularized SLSQP optimizer with explicit fallback reporting
- `backend/app/positional/portfolio/risk.py` — position and portfolio risk controls with hard veto override
- `backend/app/positional/portfolio/costs.py` — versioned configurable Indian equity cost model
- `backend/app/positional/portfolio/rebalancing.py` — monthly, weekly, threshold, and risk-triggered rebalancing
- `backend/app/positional/backtest/engine.py` — event-driven backtester with PIT, corporate actions, delisting, cash/share accounting
- `backend/app/positional/backtest/performance.py` — return, risk, and trading metrics
- `backend/app/positional/backtest/attribution.py` — PnL attribution
- `backend/app/positional/backtest/comparison.py` — consistent strategy comparison with overfitting warnings
