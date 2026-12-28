# Phase 10.2 — Architecture

## Security & Persistence Layers Added
- **Authentication & RBAC:** `backend/app/shared/auth.py` (`bcrypt` password hashing, `PyJWT` HS256 tokens, DB-backed `revoked_tokens` logout list), `backend/app/core/security.py` (Bearer JWT verification, `require_roles`, `require_user`, opt-in `X-API-Key`), `backend/app/api/routes/auth.py`.
- **Rate Limiting & Security Headers:** `backend/app/core/rate_limit.py` (per-IP/path sliding window) + middleware in `backend/app/main.py` (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Cache-Control: no-store`).
- **Account Ownership:** `paper_accounts.owner_id` FK -> `users.user_id` enforced in every account/order/fill route (`ADMIN` bypasses owner filter explicitly).
- **Persistent Governance:** `backend/app/shared/db/governance_repo.py` (`governed_models` + append-only `governance_decisions` + `audit_events`).
- **Transaction Safety & Idempotency:** `RLock` on SQLite, `SELECT ... FOR UPDATE` on PostgreSQL, `client_order_id` + SHA-256 `payload_hash` + `UniqueConstraint("account_id", "client_order_id")`.
- **Versioned Migrations:** `backend/app/shared/db/migrations.py` tracked in `schema_migrations`.
- **Frontend Workspace Completion:** `frontend/src/pages/WorkspaceDetailPages.tsx` (Experiments, Backtesting, Governance, Reports, Settings).
