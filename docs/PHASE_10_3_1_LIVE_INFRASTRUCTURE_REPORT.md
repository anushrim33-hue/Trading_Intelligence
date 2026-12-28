# Phase 10.3.1 — Live Infrastructure Smoke Test Report

**Date:** 2026-12-28  
**Project:** Trading Intelligence System (`C:\Users\anuss\.gemini\antigravity\scratch\trading-intelligence-system`)  
**Overall Live Infrastructure Status:** **PASS** (PostgreSQL 16.16 & Redis 7 containers running, healthy, and verified end-to-end using disposable databases).

> **Secret Hygiene:** All credentials were read strictly in memory from Docker container configs during the test run. No passwords, tokens, or connection URLs are printed or stored in this report.

---

## 1. Container Health Check

```text
NAMES          IMAGE                STATUS                   PORTS
tis-redis      redis:7-alpine       Up 3 minutes (healthy)   127.0.0.1:6379->6379/tcp
tis-postgres   postgres:16-alpine   Up 4 minutes (healthy)   127.0.0.1:5432->5432/tcp
```

---

## 2. Live Infrastructure Verification Matrix

| # | Check | Status | Actual Evidence |
|---|---|---|---|
| 1 | Docker containers running & healthy | **PASS** | `tis-postgres=healthy`, `tis-redis=healthy` |
| 2 | PostgreSQL connectivity | **PASS** | `PostgreSQL 16.16 on x86_64-pc-linux-musl` (`SELECT 1` succeeded) |
| 3 | Redis connectivity | **PASS** | `PING=True` |
| 4 | Disposable test databases | **PASS** | Created `tis_smoke_10_3_1` and `tis_smoke_10_3_1_restore`; both dropped on cleanup without touching default DB or volumes |
| 5 | `alembic upgrade head` against PostgreSQL | **PASS** | `Running upgrade -> 0001_baseline_phase10_3`, `tables=19, missing=[]` |
| 6 | FastAPI startup against PostgreSQL & Redis | **PASS** | `create_app()` initialized cleanly after safe `VARCHAR(64)` fix below |
| 7 | User registration, JWT auth & logout revocation (PG) | **PASS** | Admin + 2 `PAPER_TRADER` users registered, login issued HS256 JWT, post-logout `/api/v1/auth/me` returned `401` |
| 8 | Paper account creation & ownership isolation (PG) | **PASS** | Owner `200`, other user `403`, admin `200` |
| 9 | Simulated BUY/SELL orders, partial fills & reconciliation (PG) | **PASS** | `cash_diff=0.0000`, `qty=10`, `realized_pnl=303.59` |
| 10 | Duplicate `client_order_id` idempotency (PG) | **PASS** | `retry_same_id=True`, `conflict_status=409` |
| 11 | Concurrent BUY orders (independent PG sessions) | **PASS** | `statuses=['OPEN', 'REJECTED', 'REJECTED', 'REJECTED']` (no overspend) |
| 12 | Concurrent SELL orders (independent PG sessions) | **PASS** | `statuses=['REJECTED', 'REJECTED', 'OPEN', 'REJECTED']` (no oversell) |
| 13 | Redis rate limiting across 2 app instances | **PASS** | `codes=[200, 200, 200, 429]`, `retry_after_present=True` |
| 14 | Redis failure behavior (unreachable port) | **PASS** | `fail_closed_blocks=True`, `fail_open_allows=True` |
| 15 | PostgreSQL `pg_dump` & `pg_restore` (disposable DB) | **PASS** | `counts={'users': 3, 'paper_accounts': 3, 'paper_orders': 11, 'paper_fills': 4, 'paper_positions': 2, 'cash_ledger': 7, 'audit_events': 26}`, `mismatches={}` |
| 16 | Liveness & readiness endpoints | **PASS** | `live=200`, `ready=200`, `db_dialect=postgresql`, `rl=redis_connected`, `no_secret_leak=True` |

---

## 3. Real Defect Caught & Fixed During Live Testing

- **Root Cause:** `schema_migrations.version` was defined as `VARCHAR(32)` in `backend/app/shared/db/paper_models.py` and `backend/app/shared/db/migrations.py`. SQLite ignores `VARCHAR` length limits, so migration `'0002_ownership_and_idempotency_columns'` (38 characters) passed silently on SQLite, while **PostgreSQL strictly rejected it** with `psycopg.errors.StringDataRightTruncation: value too long for type character varying(32)`.
- **Minimal Safe Fix:** Widened `schema_migrations.version` to `String(64)` / `VARCHAR(64)` in both files.
- **Verification:** Re-ran the full live smoke test; all 16 checks passed (`exit code 0`).

---

## 4. Safety Invariants Preserved
- Default database and Docker volumes untouched; no destructive migrations or downgrades run.
- Live trading remains disabled (`LIVE_TRADING_ENABLED=false`, `BROKER_ADAPTER="none"`).
- No new features added and no Phase 11 work started.
