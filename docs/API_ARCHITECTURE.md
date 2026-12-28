# Phase 10 — API Architecture

Base prefix: `/api/v1`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Public health check & architecture metadata (unchanged Phase 0 contract) |
| GET | `/dashboard/overview` | Unified overview; marks live market data `DATA UNAVAILABLE / NOT CONNECTED` |
| GET | `/market/overview` | Benchmark/session overview (offline mode) |
| GET | `/factors/positional` | Approved Track A `F01–F50` registry & weights |
| GET | `/factors/intraday` | Independent Track B `I01–I50` registry & weights |
| GET | `/factors/{track}/{factor_id}` | Single factor specification |
| GET | `/strategies` | 7 positional strategies + intraday status |
| GET | `/patterns` | 8 pattern detectors + regime taxonomy |
| GET/POST | `/paper-trading/accounts` | List / create virtual paper accounts |
| GET | `/paper-trading/accounts/{id}/portfolio` | Paper portfolio summary & reconciliation |
| GET | `/paper-trading/accounts/{id}/ledger` | Immutable cash ledger |
| GET | `/paper-trading/accounts/{id}/snapshots` | Equity curve snapshots |
| POST | `/paper-trading/accounts/{id}/kill-switch` | Toggle `ACTIVE` / `HALTED` |
| POST | `/paper-trading/accounts/{id}/mark-price` | Explicit mark-to-market price update |
| GET/POST | `/paper-trading/orders` | List / submit simulated orders |
| POST | `/paper-trading/orders/{id}/fill` | Simulate full or partial fill |
| POST | `/paper-trading/orders/{id}/cancel` | Cancel open/partial order |
| GET | `/paper-trading/fills` | List simulated fills |
| GET/POST | `/governance/models` | List / register governed model manifests |
| POST | `/governance/models/{id}/transition` | Manual human-approved state transition |
| GET | `/data-center/catalog` | Shared data catalog & storage layers |
| GET/POST | `/experiments` | Research experiments |
| GET/POST | `/backtests` | Recorded backtest runs |
| GET | `/audit-events` | Platform audit trail |
| GET | `/reports/summary` | Workspace readiness report |
| GET | `/settings` | Safety invariants & preferences |
| POST | `/settings/preferences` | Persist user preference |
