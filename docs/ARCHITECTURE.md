# System Architecture — Trading Intelligence System

## Overview

The Trading Intelligence System is a single-monolith, modular research platform for Indian equities built with a **FastAPI backend** and a **React + Vite dashboard**. It avoids unnecessary microservices while enforcing hard package-level isolation between its two trading engines.

```text
                    +----------------------------------+
                    |      React + Vite Dashboard      |
                    |  (frontend/ — Recharts ready)    |
                    +----------------+-----------------+
                                     | HTTP (/api/v1/*)
                                     v
                    +----------------+-----------------+
                    |         FastAPI Backend          |
                    |  (backend/app/main.py & api/)    |
                    +---+------------+-------------+---+
                        |            |             |
          +-------------+            |             +-------------+
          v                          v                           v
+---------+----------+    +----------+----------+     +----------+----------+
| Track A: Positional|    |   Shared Platform   |     |  Track B: Intraday  |
| (app/positional/)  |    |   (app/shared/)     |     |   (app/intraday/)   |
| - Nifty 500        |    | - Point-in-time data|     | - Liquid Nifty      |
| - Daily + fund.    |    |   (Parquet/DuckDB)  |     |   100/200           |
| - 50 factors       |    | - Security master   |     | - 1m / 5m bars      |
| - 20-day rel. ret. |    | - Pattern contracts |     | - 15/30/60m labels  |
| - Batch research   |    | - Model registry    |     | - Event-driven sim  |
+--------------------+    | - PostgreSQL layer  |     +---------------------+
                          +---------------------+
```

## Non-Negotiable Isolation Rules

1. `app.positional` must **never** import from `app.intraday`.
2. `app.intraday` must **never** import from `app.positional`.
3. `app.shared` must **never** import from either `app.positional` or `app.intraday`.
4. Labels, features, training pipelines, and backtest/execution engines remain completely separate per track.
5. These rules are automatically enforced by `tests/test_architecture_isolation.py`.

## Folder Responsibilities

### Repository Root

| Path | Responsibility |
| --- | --- |
| `.env.example` | Documented environment variable template for backend, storage paths, PostgreSQL (future), and safety guards. |
| `.gitignore` | Prevents committing secrets, local market data, DuckDB/Parquet files, model artifacts, and build outputs. |
| `pyproject.toml` | Project metadata and `pytest` configuration (`pythonpath = ["backend"]`). |
| `README.md` | High-level overview, setup commands, and Phase 0 guardrails. |
| `docs/` | Architecture decisions and technical documentation (`ARCHITECTURE.md`). |
| `configs/` | Non-secret YAML configuration templates for Track A (`positional.example.yaml`) and Track B (`intraday.example.yaml`). |
| `data/raw/` | Immutable ingested market and fundamental source files (gitignored; empty in Phase 0). |
| `data/processed/` | Cleaned, validated, point-in-time Parquet datasets (gitignored; empty in Phase 0). |
| `data/warehouse/` | Local DuckDB analytical database files (gitignored; empty in Phase 0). |
| `artifacts/models/` | Serialized trained model binaries and metadata manifests (gitignored; empty in Phase 0). |
| `artifacts/experiments/` | Experiment tracking logs and evaluation outputs (gitignored; empty in Phase 0). |
| `tests/` | Automated Pytest suite covering configuration, logging, health endpoint, CORS, and package isolation. |

### Backend (`backend/app/`)

| Path | Responsibility |
| --- | --- |
| `backend/requirements.txt` | Runtime Python dependencies for Phase 0 and planned Phase 1+ quantitative/storage stack. |
| `backend/requirements-dev.txt` | Development and test dependencies (`pytest`, `httpx`, `ruff`). |
| `backend/app/main.py` | FastAPI application factory (`create_app`), lifespan logging, CORS middleware, and router mounting. |
| `backend/app/core/config.py` | Typed `pydantic-settings` configuration with validation and Phase 0 live-trading safety guard. |
| `backend/app/core/logging.py` | Centralized logging setup supporting human-readable `text` and structured `json` formats. |
| `backend/app/api/router.py` | Aggregates all versioned API routers under `/api/v1`. |
| `backend/app/api/routes/health.py` | Thin HTTP handler exposing `GET /api/v1/health` with no embedded business logic. |
| `backend/app/shared/system_status.py` | Builds the typed `HealthResponse` and track metadata outside route handlers. |
| `backend/app/shared/data/` | Phase 1 point-in-time data layer: `schemas.py`, `adapters.py`, `validation.py`, `pit.py`, `storage.py` (Parquet + DuckDB), and `ingestion.py`. |
| `backend/app/shared/security_master/` | Phase 1 `universe.py`: `SymbolMapper` and point-in-time `UniverseMembershipService`. |
| `backend/app/shared/patterns/` | Future shared pattern intelligence schemas and interfaces. |
| `backend/app/shared/experiments/` | Future experiment tracking and model registry interfaces. |
| `backend/app/shared/db/` | Phase 1 metadata layer: `models.py` and `catalog.py` (SQLAlchemy targeting PostgreSQL). |

### Track A — Positional Intelligence (`backend/app/positional/`)

| Path | Responsibility |
| --- | --- |
| `factors/` | Phase 2 positional 50-factor engine (`schemas.py`, `base.py`, `registry.py`, `fundamental.py`, `momentum.py`, `risk_activity.py`, `events.py`, `macro.py`, `normalization.py`, `scoring.py`, `gates.py`, `explainability.py`). Strictly Track A only. |
| `labels/` | Strictly isolated 20-trading-day relative-return target definitions. |
| `models/` | Mathematical scoring and ML models (Scikit-learn, LightGBM, XGBoost). |
| `portfolio/` | Cross-sectional ranking and portfolio construction rules. |
| `backtest/` | Point-in-time positional backtesting engine with transaction-cost modeling. |

### Track B — Intraday Intelligence (`backend/app/intraday/`)

| Path | Responsibility |
| --- | --- |
| `events/` | Event types and event bus interfaces for the event-driven engine. |
| `features/` | Strictly isolated intraday features derived from 1-minute and 5-minute bars. |
| `labels/` | Strictly isolated 15, 30, and 60-minute forward prediction targets. |
| `alpha/` | Intraday alpha generation models. |
| `portfolio/` | Intraday portfolio decision logic. |
| `risk/` | Pre-trade and intraday risk control guardrails. |
| `execution/` | Execution simulator only — no live broker adapter or real order routing. |

### Frontend (`frontend/`)

| Path | Responsibility |
| --- | --- |
| `frontend/package.json` | React, TypeScript, Vite, and Recharts dependencies and scripts. |
| `frontend/vite.config.ts` | Vite dev server config with `/api` proxy to FastAPI (`http://127.0.0.1:8000`). |
| `frontend/tsconfig.json` | Strict TypeScript compiler configuration. |
| `frontend/.env.example` | Optional override for backend base URL and API prefix. |
| `frontend/src/config/env.ts` | Centralized frontend API URL builder reading Vite env vars. |
| `frontend/src/types/system.ts` | Shared TypeScript interfaces matching backend API schemas. |
| `frontend/src/services/api.ts` | Typed HTTP client functions communicating with the FastAPI backend. |
| `frontend/src/components/` | Reusable presentational UI components (`StatusCard.tsx`). |
| `frontend/src/pages/` | Page-level views (`SystemOverview.tsx`). |
| `frontend/src/index.css` | Base theme variables and layout styling. |

## Roadmap Gate

Phase 0 ends with this scaffold, health endpoint, frontend shell, documentation, and passing automated tests.
**No Phase 1 work (data ingestion, database schemas, factors, or models) starts until approved.**
