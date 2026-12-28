# Paper Trading Guide (Simulation Only)

> **Warning:** This paper trading engine is strictly for research simulation. It does not connect to any live broker and does not execute real-money trades.

## Workflow
1. **Create Account** (`POST /api/v1/paper-trading/accounts`):
   - Assign `track` (`positional` or `intraday`), `starting_capital`, `max_position_weight`, `max_order_notional`, `max_gross_exposure`.
   - Automatically writes an `INITIAL_DEPOSIT` cash ledger row and initial equity snapshot.
2. **Submit Order** (`POST /api/v1/paper-trading/orders`):
   - Enforces server-side risk checks: kill switch state (`HALTED` blocks `BUY`), long-only exit check on `SELL`, max order notional, cash availability (including estimated costs), and projected position weight.
   - Violations produce a persisted `REJECTED` order with explicit `RISK_VETO` reason.
3. **Simulate Fill** (`POST /api/v1/paper-trading/orders/{order_id}/fill`):
   - Supports full and partial fills on `OPEN` / `PARTIALLY_FILLED` orders.
   - Enforces limit price constraints (`BUY` fill <= limit; `SELL` fill >= limit).
   - Deducts itemized simulated costs (placeholder research schedule: brokerage, STT on sell, exchange, GST, SEBI, stamp duty on buy, slippage).
   - Updates average entry price, realized P&L, cash ledger, equity snapshot, and audit log.
4. **Cancel Order** (`POST /api/v1/paper-trading/orders/{order_id}/cancel`):
   - Moves open/partial orders to terminal `CANCELLED` state; blocks subsequent fills.
5. **Kill Switch** (`POST /api/v1/paper-trading/accounts/{account_id}/kill-switch`):
   - `HALTED` blocks all new `BUY` entries while still permitting `SELL` exits/reductions.

## Cost Schedule Disclaimer
Statutory tax/fee rates in `SimulatedCostSchedule` are configurable research placeholders (`research-placeholder-v1`) and require verification against current exchange/SEBI circulars before real-world benchmarking.
