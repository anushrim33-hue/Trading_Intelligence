# Trading Intelligence System

A research-grade, dual-track Trading Intelligence System for Indian equities.

> **Current status:** Phase 1.1 — Data Engineering Foundation (hardened).
> No quantitative factors, ML models, trading signals, or live broker connectivity exist yet.
> PostgreSQL integration is configured via `DATABASE_URL` (`SQLAlchemy`), but remains **unverified** until tested against a live PostgreSQL instance with `psycopg` installed.

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — system boundaries and folder responsibilities
- [docs/IMPLEMENTATION_ROADMAP.md](docs/IMPLEMENTATION_ROADMAP.md) — completed and planned phases
- [docs/DECISIONS.md](docs/DECISIONS.md) — architecture decision records (ADRs)
- [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) — canonical schemas, catalog tables, and validation rules
- [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) — provider-independent adapter interfaces
- [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md) — point-in-time and missing-data policies

## Dual-Track Architecture

The system enforces strict separation between two independent trading engines while sharing only non-predictive infrastructure:

- **Track A — Positional Intelligence (`backend/app/positional/`)**
  - Nifty 500 universe
  - Daily and point-in-time fundamental data
  - 50 planned quantitative factors
  - 20-trading-day relative-return prediction horizon
  - Batch research, mathematical scoring, ML models, ranking, portfolio construction, and backtesting
- **Track B — Intraday Intelligence (`backend/app/intraday/`)**
  - Initially liquid stocks from Nifty 100/200
  - Historical 1-minute and 5-minute market data
  - 15, 30, and 60-minute prediction horizons
  - Event-driven architecture for alpha generation, portfolio decisions, risk controls, and execution simulation
- **Shared Foundation (`backend/app/shared/`)**
  - Point-in-time data foundation (Parquet + DuckDB)
  - Security master and universe management
  - Pattern intelligence contracts
  - Experiment tracking and model registry interfaces
  - PostgreSQL metadata and application records layer

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full architecture boundaries and folder responsibilities.

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, Pydantic Settings, structured logging
- **Quantitative Research (Phase 1+):** Pandas, NumPy, SciPy, Scikit-learn, LightGBM, XGBoost
- **Storage (Phase 1+):** Parquet + DuckDB (analytical), PostgreSQL (metadata & records)
- **Frontend:** React 18, TypeScript, Vite, Recharts
- **Testing:** Pytest, FastAPI TestClient

## Setup

### 1. Environment Variables

Copy the example environment files before running locally:

```powershell
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env
```

Safety defaults in `.env.example` keep `LIVE_TRADING_ENABLED=false` and `BROKER_ADAPTER=none`. The backend configuration validator explicitly rejects `LIVE_TRADING_ENABLED=true` in Phase 0.

### 2. Backend (FastAPI)

Install dependencies (optional if your active Python already has core packages):

```powershell
python -m pip install -r backend\requirements-dev.txt
```

Start the API server:

```powershell
uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Verify the health endpoint:

- `GET http://127.0.0.1:8000/api/v1/health`
- Interactive OpenAPI docs: `http://127.0.0.1:8000/docs`

### 3. Frontend (React + Vite)

```powershell
Set-Location frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. By default, Vite proxies `/api` requests to `http://127.0.0.1:8000`. To call a different API origin directly, set `VITE_API_BASE_URL` in `frontend/.env`.

### 4. Automated Tests

Run from the repository root:

```powershell
python -m pytest
```

Frontend typecheck and production build (after `npm install`):

```powershell
Set-Location frontend
npm run build
```

## Phase 0 Guardrails

- No fabricated market data or fake predictions.
- No trading strategies implemented yet.
- No live broker adapter or order placement.
- Positional and intraday packages are verified to never import each other (`tests/test_architecture_isolation.py`).
- No business logic inside API route handlers.
- Single modular FastAPI backend and single React SPA (no unnecessary microservices).
