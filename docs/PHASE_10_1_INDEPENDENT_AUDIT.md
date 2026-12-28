# Phase 10.1 — Independent Integration & Safety Audit

**Date:** 2026-12-28  
**Scope:** Full audit of Phase 10 (`paper_trading.py`, `paper_models.py`, `workspace_repo.py`, `security.py`, `api/routes/*`, `frontend/src/*`).  
**Status:** Not production-ready — research & paper-trading prototype with documented blockers below.

---

## 1. Exact Verification Results
- **Backend pytest (`python -m pytest -v`):** **122 passed, 2 warnings in 7.02s** (7 new Phase 10.1 audit regression tests in `tests/test_phase10_1_audit.py`; 2 pre-existing `sklearn` 1.10 `FutureWarning`s in `test_phase3_positional_models.py`).
- **Frontend build (`npm run build` in `frontend/`):** **Succeeded** (`tsc --noEmit && vite build`, 2675 modules, 0 errors, `4.91s`).
- **Architecture isolation (`tests/test_architecture_isolation.py`):** **Passed**.
- **Health endpoint & safety invariants (`tests/test_health.py`, `tests/test_config.py`):** **Passed** (`live_trading_enabled=False`, `broker_adapter="none"`).

---

## 2. Defects Discovered & Fixed

| Severity | Area | Defect | Fix Applied | Regression Test |
|---|---|---|---|---|
| **Critical** | Risk Controls (`paper_trading.py`) | `MARKET BUY` orders with `reference_price=None` skipped `max_order_notional`, `cash_balance`, `max_position_weight`, and `max_gross_exposure` checks. | Fail closed: `MARKET BUY` without positive `reference_price` is now `REJECTED` with `RISK_VETO`. | `test_market_buy_without_reference_price_fails_closed` |
| **High** | Paper Accounting (`paper_trading.py`) | Multiple `OPEN` / `PARTIALLY_FILLED` `BUY` orders could each check full `cash_balance` without reserving cash committed by earlier open orders. | Added open-order cash reservation (`available_cash = cash_balance - reserved_cash`). | `test_open_buy_reservation_prevents_overspending_cash` |
| **High** | Long-Only Guard (`paper_trading.py`) | Multiple `OPEN` `SELL` orders could each pass `quantity <= held_qty` without reserving shares already committed to open sells. | Added open-order share reservation (`available_sell_qty = held_qty - reserved_sell_qty`). | `test_open_sell_reservation_prevents_overselling_long_only` |
| **High** | Risk Controls (`paper_trading.py`) | `max_gross_exposure` was stored on `PaperAccountORM` but never enforced in `submit_order`. | Enforced `(current_mv + reserved_buy_notional + est_notional) / equity_est <= max_gross_exposure`. | `test_max_gross_exposure_is_enforced` |
| **Medium** | Frontend (`App.tsx`) | Top bar `warningsCount={3}` was hardcoded instead of read from `/api/v1/dashboard/overview`. | Wired `warningsCount` dynamically from `overview.intelligence_overview.warnings.length`. | Frontend build verified |

---

## 3. Unresolved Defects & Production Blockers (Honest Assessment)

### High Priority
1. **No multi-user authentication or per-user account isolation:** `X-API-Key` is a shared opt-in header (unset by default in dev/test). There is no user identity or `owner_id` column on `paper_accounts`, so any caller with access can read or mutate any account ID.
2. **Governance manifest persistence gap:** `ModelGovernanceRegistry._models` is in-memory only; while transition audit rows persist to `governance_decisions`, registered model manifests are lost on process restart (explicitly proven by `test_paper_trading_persists_across_app_restart`).
3. **No DB-level row locking for true concurrent submissions:** Under multi-worker PostgreSQL, `submit_order` and `simulate_fill` will need `SELECT ... FOR UPDATE` inside transactions to prevent race conditions across concurrent workers.
4. **No duplicate-order idempotency key:** `submit_order` does not yet accept a `client_order_id` uniqueness constraint to deduplicate retried HTTP requests.

### Medium Priority
5. **PostgreSQL & Alembic migrations unverified:** `psycopg`/PostgreSQL are not installed in this environment. Schema creation uses `Base.metadata.create_all` on SQLite only; migrations are not implemented.
6. **Placeholder cost schedule:** `SimulatedCostSchedule` (`research-placeholder-v1`) uses illustrative rates requiring verification against current NSE/SEBI statutory circulars.
7. **Frontend placeholder/shared views:**
   - `Portfolio` nav item currently renders `<PaperTradingPage />`.
   - `Positional Research` and `Intraday Research` nav items render `<FactorLaboratory />` scoped to their respective track.
   - `GovernancePage` is read-only in the UI (registration/transition currently via API only).
   - `Experiments`, `Backtesting`, `Reports`, and `Settings` render raw JSON workspace panels rather than rich interactive forms.
8. **CORS hardening:** `allow_headers=["*"]` with `allow_credentials=True` should be tightened to explicit headers (`Accept`, `Content-Type`, `X-API-Key`) before any public deployment.
9. **Default secret placeholder:** `Settings.postgres_password` defaults to `"change_me"` and must be overridden via environment variables in production.

---

## 4. Verified Passing Areas
- **Exact accounting reconciliation** after partial fills (`equity = starting_capital + realized_pnl + unrealized_pnl - buy_side_costs`).
- **Weighted-average entry price** accurately computed across multi-fill buys (`test_multi_fill_weighted_avg_and_equity_reconciliation`).
- **Rejected & cancelled orders** never alter cash balance, positions, or cash ledger.
- **Limit price enforcement** prevents BUY fills above limit and SELL fills below limit.
- **Kill switch** blocks new BUY entries when `HALTED` and logs audit events on manual toggle/reset.
- **No fabricated live market data:** all live market/benchmark/pattern feeds explicitly report `DATA UNAVAILABLE / NOT CONNECTED`.
- **Track isolation:** Track A (`F01–F50`, `F35` caveat preserved) and Track B (`I01–I50`) remain strictly isolated; 7 positional strategies and 8 pattern detectors match their registries.
- **No live broker / no real-money execution:** `live_trading_enabled=False`, `broker_adapter="none"`.
