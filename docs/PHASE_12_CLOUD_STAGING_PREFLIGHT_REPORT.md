# PHASE 12 — CLOUD STAGING DEPLOYMENT READINESS PREFLIGHT REPORT

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero Git init/push, zero cloud resources created, zero deployments, zero migrations, zero DB edits, zero secret values printed)*  
**Target Architecture:** Frontend (**Vercel**) · Backend (**Render Web Service / FastAPI**) · Database (**Render PostgreSQL staging**) · Source Control (**Private GitHub repo**)

---

## 1. Overall Readiness Verdict

> **OVERALL VERDICT: `BLOCKED`** *(do NOT push/deploy as-is — 3 quick P0 blockers must be fixed first)*

| Area | Verdict | Summary |
| :--- | :---: | :--- |
| **GitHub Readiness** | **`BLOCKED`** | `.git` not initialized; **`.gitignore` misses `*.sqlite*`, `*.db`, `data/workspace/`, `backend/data/`, `*.pem`, `*.key`, `.env.*`** — running `git add .` today would commit local SQLite DBs & backups. |
| **Backend Readiness** | **`BLOCKED`** | **`backend/requirements.txt` is missing `bcrypt`, `PyJWT`, `redis`, and `alembic`.** Also lacks `render.yaml` / `Dockerfile`, and `staging` skips `production_checks.py` hardening. |
| **Frontend Readiness** | **`READY WITH LIMITATIONS`** | Vite build passes (`tsc --noEmit && vite build`), all `fetch()` calls use `buildApiUrl()` + `VITE_API_BASE_URL`; no React Router (state-based tabs in `App.tsx`, so no deep-link URLs); `vercel.json` not yet created. |
| **Database Readiness** | **`READY WITH LIMITATIONS`** | `4` linear Alembic migrations (`0001`→`0004`) support `DATABASE_URL` env override, and Render PG staging can start empty; must use `postgresql+psycopg://` scheme and run `alembic upgrade head` (requires adding `alembic` to `requirements.txt`). |
| **Security Readiness** | **`READY WITH LIMITATIONS`** | Strong fail-closed validators exist for `APP_ENV=production`, **but NOT `APP_ENV=staging`**; `TrustedHostMiddleware` is not attached in `main.py`; OpenAPI/Swagger docs are exposed by default. |

---

## 2. Task 1 — Project Structure & Build/Run Commands

- **Root:** `backend/`, `frontend/`, `configs/`, `data/`, `docs/`, `scripts/`, `tests/`, `artifacts/`, `alembic.ini`, `docker-compose.postgres.yml`, `docker-compose.redis.yml`, `pyproject.toml`, `.gitignore`, `.env.example`, `README.md`.
- **Missing deploy files:** `render.yaml`, `vercel.json`, `frontend/vercel.json`, `Dockerfile`, `backend/Dockerfile`, `.env`, `backend/.env`, `frontend/.env`.
- **Local `data/` sizes:** `raw/` (`309.09 MB`), `warehouse/` (`100.16 MB`), `manifests/` (`8.18 MB`), `processed/` (`1.76 MB`), `workspace/` (`1.51 MB`).
- **Build / Run Commands:**
  - **Backend:** `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - **Frontend build:** `cd frontend && npm ci && npm run build` (`tsc --noEmit && vite build` → `frontend/dist`)
  - **Frontend dev:** `cd frontend && npm run dev`
  - **Migrations (from repo root):** `alembic upgrade head` *(with `DATABASE_URL` pointing to Render PG using `postgresql+psycopg://`)*

---

## 3. Task 2 — GitHub Readiness & Sensitive Files (Names/Paths Only)

- **Git initialized:** `False` (no `.git` directory).
- **Remote configured:** None.
- **`.gitignore` exists:** `True` — currently ignores `.env`, `.env.local`, `frontend/.env`, `frontend/.env.local`, `data/raw/*`, `data/processed/*`, `data/warehouse/*`, `artifacts/models/*`, `*.parquet`, `*.duckdb`, `*.pkl`, `*.joblib`, `node_modules/`.
- **CRITICAL `.gitignore` gaps:** Missing `*.sqlite`, `*.sqlite*`, `*.db`, `data/workspace/`, `backend/data/`, `.env.*` (with `!.env.example`), `*.pem`, `*.key`, `*.crt`, `*.p12`.
- **Existing local sensitive/DB files found (NOT printed/read):**
  - `data/workspace/tis_workspace.sqlite`
  - `data/workspace/practice_sandbox.sqlite`
  - `data/workspace/backups/tis_workspace_pre_alembic_*.sqlite` *(3 backup files)*
  - `backend/data/workspace/tis_workspace.sqlite`
  - Templates (safe): `.env.example`, `frontend/.env.example`.

---

## 4. Task 3 — Backend Deployment Readiness

- **Entrypoint:** `backend/app/main.py` (`app = create_app()`).
- **Host / Port binding:** Defaults to `127.0.0.1:8000` in `config.py`; Render must run `--host 0.0.0.0 --port $PORT`.
- **Health check:** `GET /api/v1/health` (exempt from rate limiter in `main.py:66`).
- **CORS:** Explicit allowlist parsed from `CORS_ORIGINS` (`config.py:108-114`), credentials enabled.
- **Database resolution (`deps.py:22-28`):** Uses `settings.database_url` if set; otherwise creates local `data/workspace/tis_workspace.sqlite`.
- **Missing packages in `backend/requirements.txt` (verified via import scan):**
  - **`bcrypt`** (used for password hashing)
  - **`PyJWT`** (`import jwt`)
  - **`redis`** (required for shared rate limiting)
  - **`alembic`** (required for migrations)
  - *(Note: `pydantic-settings>=2.6.0` is already present.)*
- **Local file-path dependencies (will be absent on ephemeral Render disk unless externally provided):**
  - `data/warehouse/nse_daily_eq_cache.parquet` (`100.16 MB`, gitignored) — used by `terminal_market.py` & `dataset_engine.py`.
  - `data/workspace/practice_sandbox.sqlite` — hardcoded in `reviewer_enablement.py:24` (`DEFAULT_PRACTICE_DB_PATH`).
  - `docs/PHASE_11_8_EVENT_REVIEW_STATUS.csv` — read by `membership_review.py:32` (available if `docs/` is pushed to private GitHub repo).
  - `data/raw/` (`309.09 MB`, gitignored) — PDFs referenced by disk SHA-256 verification.

---

## 5. Task 4 — Frontend Deployment Readiness

- **Build command / output:** `npm run build` (`tsc --noEmit && vite build`) → `dist`.
- **Root directory on Vercel:** `frontend`.
- **API base URL handling:** Clean — `frontend/src/config/env.ts` reads `VITE_API_BASE_URL` and `VITE_API_V1_PREFIX` (`/api/v1`). No hardcoded `localhost` / `127.0.0.1` in any `fetch()` call *(only a display text reference `127.0.0.1:8000` in `SystemOverview.tsx:114`)*.
- **Routing:** State-based tabs (`useState<NavSection>("charts")` in `App.tsx:29`), **not** React Router. Page refreshes work without 404s, though URL deep-linking per screen is not implemented. Still recommend adding `frontend/vercel.json` with SPA rewrite `/(.*) -> /index.html`.
- **Auth tokens:** Passed via `Authorization: Bearer ...` header (`localStorage` / in-app auth flow).

---

## 6. Task 5 — Database Safety

- **Current local DB:** SQLite (`data/workspace/tis_workspace.sqlite`, stamped at `0004_phase11_10_ca_queue`; `practice_sandbox.sqlite` separate). **NOT touched, copied, uploaded, or migrated.**
- **Alembic migrations (linear, `4` revisions):**
  1. `0001_baseline_phase10_3.py`
  2. `0002_phase11_8_7_membership_review.py`
  3. `0003_phase11_8_13_ai_review_table.py`
  4. `0004_phase11_10_ca_evidence_queue.py`
- **`alembic.ini` & `backend/alembic/env.py`:** Properly override `sqlalchemy.url` with `os.getenv("DATABASE_URL")` (no secrets stored).
- **Render PG URL caveat:** Render issues `postgres://` or `postgresql://` URLs; convert to **`postgresql+psycopg://`** for SQLAlchemy + `psycopg` v3 compatibility.
- **Empty staging DB:** Can be initialized cleanly and independently with `alembic upgrade head` once `alembic` is added to `requirements.txt`.

---

## 7. Task 6 — Security Readiness

| Control | Current State | Staging Action Required |
| :--- | :--- | :--- |
| **Prod/Staging Validator** | `production_checks.py` enforces strict rules **only when `APP_ENV == "production"`** | Extend checks to `staging` (or run staging with `ENFORCE_USER_AUTH=true`, `DEBUG=false`, strong `AUTH_SECRET_KEY`). |
| **`TrustedHostMiddleware`** | **Not attached** in `main.py` (`TRUSTED_HOSTS` setting unused) | Attach `TrustedHostMiddleware` with Render/Vercel hostnames. |
| **OpenAPI / Swagger UI** | Exposed by default (`/docs`, `/redoc`, `/openapi.json`) | Disable (`docs_url=None, redoc_url=None`) or restrict behind auth in public staging. |
| **Live Trading Guard** | Hard-locked (`LIVE_TRADING_ENABLED=false`, `BROKER_ADAPTER=none`) | Verified safe — keep locked. |
| **Security Headers** | `nosniff`, `DENY`, `strict-origin-when-cross-origin`, `no-store` | Verified present in `main.py:77-82`. |
| **CORS** | Non-wildcard explicit allowlist supported | Set `CORS_ORIGINS` to exact Vercel HTTPS origin(s). |
| **Rate Limiting** | In-memory fallback if `REDIS_URL` unset; Redis supported | Provision managed Redis or note single-instance staging limitation. |
| **DB TLS** | PG connection string supports `sslmode=require` | Enforce SSL on Render PostgreSQL URL. |

---

## 8. Task 7 — Recommended Staging Deployment Design

### Environment-Variable **NAMES ONLY** (never values)
- **Render Backend:** `APP_NAME`, `APP_ENV`, `DEBUG`, `LOG_LEVEL`, `LOG_FORMAT`, `API_V1_PREFIX`, `CORS_ORIGINS`, `TRUSTED_HOSTS`, `DATABASE_URL`, `AUTH_SECRET_KEY`, `ENFORCE_USER_AUTH`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `JWT_ISSUER`, `JWT_AUDIENCE`, `RATE_LIMIT_PER_MINUTE`, `RATE_LIMIT_FAIL_CLOSED`, `REDIS_URL`, `LIVE_TRADING_ENABLED`, `BROKER_ADAPTER`.
- **Vercel Frontend:** `VITE_API_BASE_URL`, `VITE_API_V1_PREFIX`.

### Service Configuration
- **Render PostgreSQL (Staging):** Dedicated managed PG instance (SSL enabled, `0` local SQLite data uploaded).
- **Render Web Service (FastAPI):**
  - Root directory: `backend` (or repo root with `--app-dir backend`).
  - Build: `pip install -r backend/requirements.txt`
  - Pre-Deploy: `alembic upgrade head`
  - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --app-dir backend`
  - Health check path: `/api/v1/health`
- **Vercel Frontend:**
  - Root directory: `frontend`
  - Build: `npm run build` | Output: `dist` | Framework: `Vite`
  - `frontend/vercel.json`: SPA fallback rewrite `/(.*) -> /index.html`.

### Deployment Sequence & Rollback
1. **Stage 2 (after approval):** Fix `.gitignore`, add missing packages to `backend/requirements.txt`, add `render.yaml` & `frontend/vercel.json`, attach `TrustedHostMiddleware`, gate Swagger docs, and enforce staging auth.
2. Initialize **private** GitHub repository and verify `git status` shows zero `.sqlite`, `.env`, `data/raw`, or `data/warehouse` files before first push.
3. Provision **Render PostgreSQL (staging)** → **Render Web Service** (set env vars, run `alembic upgrade head`) → verify `/api/v1/health`.
4. Provision **Vercel** pointing to `frontend/` with `VITE_API_BASE_URL` = Render HTTPS URL.
5. **Rollback:** Roll back Render deploy to previous build / Vercel instant rollback to previous deployment; PG schema changes require tested downgrade or staging DB snapshot restore.

### Post-Deployment Test Checklist
- `GET /api/v1/health` returns `200`.
- Unauthenticated `GET /api/v1/practice/history` & `POST /api/v1/membership-review/...` return `401`.
- Authenticated `ADMIN`/`RESEARCHER` JWT login succeeds; CORS allows Vercel origin and blocks random origins.
- Alembic version on Render PG = `0004_phase11_10_ca_queue`.
- Graceful error message (not 500 traceback) on market-cache endpoints when `nse_daily_eq_cache.parquet` is absent.
- Live trading remains `false` / `broker_adapter = "none"`.

---

## 9. Blockers Grouped by Severity

- **P0 (Must fix before Git push / deploy):**
  1. Add `*.sqlite*`, `*.db`, `data/workspace/`, `backend/data/`, `*.pem`, `*.key`, `.env.*` to `.gitignore`.
  2. Add `bcrypt`, `PyJWT`, `redis`, and `alembic` to `backend/requirements.txt`.
  3. Create `render.yaml` and `frontend/vercel.json`, and normalize Render `DATABASE_URL` to `postgresql+psycopg://`.
- **P1 (Must fix before public staging exposure):**
  4. Enforce `staging` security checks (`ENFORCE_USER_AUTH=true`, `DEBUG=false`, strong `AUTH_SECRET_KEY`).
  5. Wire `TrustedHostMiddleware` and gate `/docs` & `/redoc` in `main.py`.
  6. Decide how `nse_daily_eq_cache.parquet` (`100.16 MB`) and `practice_sandbox.sqlite` will be served in Render (object storage vs graceful staging-lite mode vs persistent disk).
- **P2 (Nice to have):**
  7. Remove cosmetic `127.0.0.1:8000` label in `SystemOverview.tsx:114`.
  8. Add URL-based routing (React Router) if shareable deep links are desired.

---

## 10. Exact Next Actions (Waiting for Approval)

Approve Stage 2 remediation to apply the 3 `P0` + 2 `P1` code/config fixes (`.gitignore`, `backend/requirements.txt`, `render.yaml`, `frontend/vercel.json`, `TrustedHostMiddleware` + Swagger gating + staging validator). **Do NOT deploy or push until Stage 2 is verified.**

**STOP:** Stage 1 Read-Only Preflight complete. Waiting for your approval.
