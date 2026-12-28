# Phase 10 — Integration Plan

**Project:** Trading Intelligence System (`C:\Users\anuss\.gemini\antigravity\scratch\trading-intelligence-system`)  
**Scope:** Unified Trading Intelligence Dashboard, Research Workspace & Paper Trading Platform  
**Status:** Active Implementation (research and paper trading only; live broker disabled)

---

## 1. Existing Phase 0–9 Inventory

| Phase | Module Path | Status | Reused In Phase 10 |
|---|---|---|---|
| 0 | `backend/app/main.py`, `core/config.py`, `core/logging.py`, `api/router.py`, `api/routes/health.py`, `shared/system_status.py` | Complete | FastAPI app factory, settings, CORS, `/api/v1/health` (preserved unchanged) |
| 1 / 1.1 | `backend/app/shared/data/*`, `shared/security_master/universe.py`, `shared/db/models.py`, `shared/db/catalog.py` | Complete | `DataCatalogRepository`, dataset catalog, ingestion runs, quality issues |
| 2 / 2.1 | `backend/app/positional/factors/*` | Complete | Exact approved 50-factor registry (`F01–F50`), weights (`25/30/20/10/15`), gate definitions, `F35` caveat |
| 3 / 3.1 | `backend/app/positional/labels/targets.py`, `positional/models/*`, `shared/experiments/registry.py` | Complete | Model schemas, experiment manifests, approval gate |
| 4 / 4.1 | `backend/app/positional/portfolio/*`, `positional/backtest/*` | Complete | 7 positional strategies (`STRATEGY_SPECS`), risk limits, cost model, backtest metadata |
| 5 / 5.1 / 5.2 | `backend/app/intraday/data/*` | Complete | Intraday calendar, timestamp policy, catalog isolation |
| 6 / 6.1 | `backend/app/intraday/alpha/*`, `intraday/labels/horizons.py` | Complete | Independent 50-factor intraday registry (`I01–I50`), weights (`25/20/15/15/10/10/5`) |
| 7 / 7.1 | `backend/app/intraday/risk/*`, `intraday/execution/*` | Complete | Intraday risk & kill-switch state concepts, execution simulation metadata |
| 8 / 8.1 / 8.2 | `backend/app/patterns/*`, `positional/patterns/`, `intraday/patterns/` | Complete | 8 pattern detectors (`PATTERN_METADATA_TABLE`), regime & suitability metadata |
| 9 / 9.1 / 9.2 | `backend/app/governance/*` | Complete | `ModelGovernanceRegistry`, lifecycle transitions, audit events, human-only approval |

## 2. Existing Endpoints
- `GET /api/v1/health` — Public service health check & architecture metadata.

## 3. Existing Frontend
- React 18 + Vite 6 + TypeScript + Recharts (`frontend/src/`)
- Single placeholder page (`SystemOverview.tsx`) calling `/api/v1/health`.

## 4. Phase 10 Additions

### Backend Persistence (`backend/app/shared/db/paper_models.py`)
SQLAlchemy ORM tables (PostgreSQL production target, SQLite test compatibility):
- `paper_accounts`
- `cash_ledger`
- `paper_orders`
- `paper_fills`
- `paper_positions`
- `portfolio_snapshots`
- `research_experiments`
- `backtest_runs`
- `governance_decisions`
- `audit_events`
- `user_preferences`

### Backend Services (`backend/app/shared/paper_trading.py`, `backend/app/shared/db/workspace_repo.py`)
- Virtual account management, starting capital, cash ledger, server-side risk checks (max position weight, max order notional, cash availability, kill-switch halt, long-only exit validation).
- Market and limit order simulation with partial fills, configurable statutory cost/slippage/impact estimation (clearly marked simulated), average entry price, realized/unrealized P&L, cash reconciliation.
- Audit event logging for all mutations.
- No imports from `app.positional` or `app.intraday` inside `app.shared` (preserving `test_architecture_isolation.py`).

### Backend API Routes (`backend/app/api/routes/`)
- `dashboard.py` — Unified overview aggregation (live data marked `DATA UNAVAILABLE / NOT CONNECTED`)
- `market.py` — Market overview & session status (explicitly unavailable without feed)
- `factors.py` — Track A (`F01–F50`) and Track B (`I01–I50`) read-only registries
- `strategies.py` — 7 positional strategies + intraday strategy status
- `patterns.py` — 8 pattern detectors + regime taxonomy
- `positional.py` — Track A workspace summary
- `intraday.py` — Track B workspace summary & session calendar status
- `paper_trading.py` — Accounts, orders, fills, positions, ledger, snapshots, kill-switch toggle, order cancellation
- `portfolio.py` — Paper portfolio summary & exposure breakdown
- `backtests.py` — Recorded backtest runs (create/list; never fabricates results)
- `governance.py` — Governed model registry & manual-approval lifecycle transitions
- `data_center.py` — Shared data catalog & ingestion runs
- `experiments.py` — Research experiment records
- `reports.py` — Generated workspace report summaries
- `settings.py` — Workspace user preferences & safety invariants

### Frontend Terminal (`frontend/src/`)
Dark institutional layout with 15 sidebar views, top status bar, Recharts visualizations for real API-backed data (factor category weights, paper account equity/cash breakdown, order history), and explicit `DATA UNAVAILABLE / NOT CONNECTED` states wherever live market data is absent.

## 5. Non-Negotiable Safety Boundaries
- `LIVE_TRADING_ENABLED=false` and `BROKER_ADAPTER=none` strictly enforced.
- Never fabricate live prices, predictions, or backtest profitability.
- Never modify approved Track A 50-factor weights, Phase 7 risk controls, or Phase 9 governance logic.
- Unapproved models cannot be marked production-approved.
