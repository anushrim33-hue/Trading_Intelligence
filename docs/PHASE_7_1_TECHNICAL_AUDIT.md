# Phase 7.1 — Intraday Risk & Execution Technical Audit

## Findings & Fixes Applied

| # | Severity | File & Function | Defect | Fix Applied |
| --- | --- | --- | --- | --- |
| 1 | **HIGH** | `execution/fill_simulator.py`, `execution/schemas.py` | No `remaining_quantity` tracking or terminal-order guard (`FILLED`/`CANCELLED`/`REJECTED` could be re-filled). | Added `remaining_quantity` property, cumulative weighted average price/cost tracking across partial fills, and `ValueError` guard on terminal orders. |
| 2 | **HIGH** | `execution/fill_simulator.py` | Limit buy/sell orders used `limit_price` instead of favorable `bar_open` price improvement when market opened better than limit. | Uses `min(bar_open, limit_price)` for buy and `max(bar_open, limit_price)` for sell. |
| 3 | **HIGH** | `execution/lifecycle.py` | Break-even stop check was missing. | Added `break_even_stop_active` triggering `BREAK_EVEN_STOP` hard exit when `current_price <= entry_price`. |
| 4 | **MEDIUM** | `risk/sizing.py` | `risk_budget_fraction` was not upper-bounded to `1.0`, allowing risk above `max_risk_per_trade_pct`. | Clamped `bounded_fraction = min(1.0, max(0.0, risk_budget_fraction))`. |

## Tests Added (`tests/test_phase7_1_audit.py`)
- `test_partial_multi_fill_reconciliation_and_terminal_order_guard`
- `test_limit_order_price_improvement_when_bar_opens_below_buy_limit`
- `test_break_even_stop_and_risk_budget_fraction_clamping`

## Track Isolation & Remaining Limitations
- Zero edits to `backend/app/positional/` or the approved positional 50-factor registry.
- Cost, slippage, and impact rates remain configurable research placeholders pending external verification.
- Kill-switch state is currently in-memory (`IntradayKillSwitch.audit_log`); persistent database storage across process restarts belongs to deployment hardening.
- **Phase 8 has NOT started.**
