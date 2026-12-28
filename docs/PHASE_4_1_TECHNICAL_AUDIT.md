# Phase 4.1 — Strategy, Portfolio & Backtesting Technical Audit

## Files Inspected
- `backend/app/positional/portfolio/strategies.py`, `selector.py`, `stock_selection.py`
- `backend/app/positional/portfolio/entry_exit.py`, `sizing.py`, `optimizer.py`
- `backend/app/positional/portfolio/risk.py`, `costs.py`, `rebalancing.py`
- `backend/app/positional/backtest/engine.py`, `performance.py`, `attribution.py`, `comparison.py`

## Issues Discovered & Fixes Applied

| # | Severity | Area | Finding | Fix Applied |
| --- | --- | --- | --- | --- |
| 1 | **HIGH** | Backtester (`engine.py`) | Rounding on buy-side cost scaling could push `notional + cost` slightly above `cash` by fractions of a cent. | Added explicit post-cost clamp `if (notional + cost) > cash: notional = max(0.0, cash - cost)`. |
| 2 | **HIGH** | Performance (`performance.py`) | Missing `win_rate`, `avg_gain`, `avg_loss`, and `profit_factor` metrics. | Implemented all four from daily return series (clearly distinct from closed-trade metrics). |
| 3 | **MEDIUM** | Integration | Each Phase 4 module is independently clean and tested, but no single top-level end-to-end orchestrator chains Phase 3 → selector → sizing → risk → backtest → attribution automatically yet. | Documented transparently as a remaining integration item (not faked). |
| 4 | **MEDIUM** | Optimizer (`optimizer.py`) | Singular covariance and tight single-stock caps needed explicit regression testing. | Added `test_optimizer_handles_singular_covariance_and_tight_caps` confirming shrinkage & feasibility. |
| 5 | **LOW** | Risk (`risk.py`) | Hard vetoes (`STOP_LOSS`, `VOLATILITY_STOP`, `TRAILING_STOP`, `MAX_GROSS_EXPOSURE`, `SECTOR_CONCENTRATION`, `PORTFOLIO_CVAR_95`, `PORTFOLIO_MAX_DRAWDOWN`) are cleanly separated from `research_alert` (`MAX_POSITION_EXPOSURE`, `MAX_TURNOVER`). | Verified via tests. |

## Accounting Reconciliation Verified
- Tested in `test_backtest_exact_accounting_reconciliation_with_dividend_and_costs`:
  `initial_capital + realized_pnl + dividends - total_costs == ending_equity` within `0.05` rounding tolerance, cash never goes negative, execution occurs strictly on `t+1` close.

## Remaining Limitations
- Transaction cost assumptions remain configurable research placeholders pending live broker/NSE circular verification.
- No real historical Indian equity dataset loaded yet; zero profitability claims are made.
- End-to-end multi-module runner chaining Phase 3 → Phase 4 automatically can be added once real data is onboarded.
- **Phase 5 has NOT started.**

## Approval Recommendation
- **Ready for Phase 4 approval** with the limitations noted above.
