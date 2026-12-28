# Security and Safety Controls

- **No Live Trading:** `Settings.live_trading_enabled` is validated to disallow `True`; `broker_adapter` is strictly `"none"`.
- **No Fabricated Data:** Endpoints return `DATA UNAVAILABLE / NOT CONNECTED` when real market feeds or catalog datasets are absent.
- **No Auto-Approval:** `ModelGovernanceRegistry` enforces valid sequential state transitions and requires explicit human approver name and rationale.
- **Opt-In API Authentication:** When `API_AUTH_KEY` is configured in `.env`, all mutating endpoints enforce constant-time `X-API-Key` validation via `app.core.security.verify_api_key`. `/api/v1/health` remains public.
- **Server-Side Risk Enforcement:** Paper trading rejects oversized orders, short-selling attempts, insufficient-cash buys, and new entries when the account kill switch is `HALTED`.
- **Audit Logging:** Account creation, order submissions/rejections/cancellations, fills, mark-price updates, kill-switch changes, governance decisions, experiments, and backtest registrations all write append-only rows to `audit_events`.
- **PostgreSQL Verification Status:** PostgreSQL (`DATABASE_URL`) is the target production database; automated tests run on SQLite because `psycopg`/PostgreSQL are not installed in this environment.
