# Phase 10.2 — Implementation Plan

**Project:** Trading Intelligence System  
**Scope:** Production Infrastructure Hardening (Phases 0–10.1 baseline)  
**Environment Capabilities Checked:** `bcrypt` INSTALLED, `PyJWT` (`jwt`) INSTALLED, `alembic` MISSING, `psycopg`/`psycopg2` MISSING.

## Architecture & Changes
1. **Configuration & Security (`backend/app/core/config.py`, `backend/app/core/security.py`, `backend/app/core/rate_limit.py`)**
   - `AUTH_SECRET_KEY` (required in production via validator; explicit dev default flagged non-prod).
   - `ACCESS_TOKEN_EXPIRE_MINUTES` (default `60`).
   - `ENFORCE_USER_AUTH` (forced `True` in `production`; opt-in in local/test to keep legacy Phase 10/10.1 tests green while all Phase 10.2 tests run strictly with `enforce_user_auth=True`).
   - Security response headers middleware (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Cache-Control: no-store` on API responses).
   - In-memory sliding-window rate limiter for auth/mutating endpoints.
   - Tightened CORS (`allow_headers=["Accept", "Content-Type", "Authorization", "X-API-Key"]`).
2. **Database Models (`backend/app/shared/db/paper_models.py`)**
   - `users` (`user_id`, `username` unique, `email` unique, `password_hash`, `role`, `is_active`, `created_at`).
   - `revoked_tokens` (`jti` PK, `expires_at`, `revoked_at`).
   - `governed_models` (persistent manifests: `model_id` PK, `track`, `model_type`, `model_version`, `dataset_version`, `feature_registry_version`, `manifest_json`, `validation_report_ref`, `state`, `approved_by`, `approved_at`, `rejection_reason`, unique `(model_type, model_version, track)`).
   - `schema_migrations` (`version` PK, `description`, `applied_at`).
   - Add `owner_id` (nullable FK to `users.user_id`, indexed) on `paper_accounts`.
   - Add `client_order_id` + `payload_hash` + `UniqueConstraint("account_id", "client_order_id")` on `paper_orders`.
3. **Authentication & RBAC Service (`backend/app/shared/auth.py`)**
   - `bcrypt` password hashing & verification (never stores plaintext, never returns hash).
   - `PyJWT` HS256 signed access tokens with `sub`, `role`, `username`, `jti`, `iat`, `exp`.
   - Token revocation (`logout`) persisted in `revoked_tokens`.
   - Roles: `ADMIN`, `RESEARCHER`, `PAPER_TRADER`, `READ_ONLY`.
4. **Persistent Model Governance (`backend/app/shared/db/governance_repo.py`)**
   - Persists full model manifests + append-only `governance_decisions` lifecycle history.
   - Blocks duplicate `(model_type, model_version, track)`, blocks invalid state transitions, enforces explicit human approver, and blocks self-approval by the model creator unless `ADMIN`.
5. **Transaction Safety & Order Idempotency (`backend/app/shared/paper_trading.py`)**
   - `SELECT ... FOR UPDATE` on PostgreSQL (`dialect.name == "postgresql"`), thread-level `threading.RLock()` serialization for SQLite concurrent writes.
   - `client_order_id` idempotency: identical payload returns existing order; conflicting payload hash raises `ValueError` (`409 Conflict`).
   - Preserves all Phase 10.1 cash/share reservations, `MARKET BUY` `reference_price` guard, `max_order_notional`, `max_position_weight`, `max_gross_exposure`, and kill switch.
6. **Versioned Migrations (`backend/app/shared/db/migrations.py`)**
   - Ordered, versioned upgrade/downgrade migrations tracked in `schema_migrations`.
   - Honest note: `alembic` and `psycopg`/PostgreSQL are not installed in this environment; PostgreSQL remains **unverified**.
7. **Frontend Workspace Completion (`frontend/src/`)**
   - Proper structured tables, search/filtering, loading/empty/error states for **Experiments**, **Backtesting**, **Reports**, **Settings**, and **Governance**.
   - Zero fabricated market values.
8. **Tests & Docs**
   - All 7 requested `tests/test_phase10_2_*.py` suites + 7 requested Phase 10.2 docs.
