# Phase 11.9 — API & Frontend Integration Report

**Date:** `2026-12-28`

## API Endpoints Added (`/api/v1/research/*`)
| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/v1/research/readiness` | `GET` | Overall, Track A exploratory/ML, Track B intraday statuses, fingerprint & live blockers |
| `/api/v1/research/datasets` | `GET` | Dataset inventory, eligibility & limitations |
| `/api/v1/research/features` | `GET` | 26 Track A PIT-safe features + Track B `BLOCKED` specs |
| `/api/v1/research/targets` | `GET` | 7 Track A & B target definitions |
| `/api/v1/research/validation/folds` | `GET` | Expanding / rolling chronological walk-forward folds |
| `/api/v1/research/experiments` | `GET` | Experiment registry via existing `WorkspaceRepository` |
| `/api/v1/research/blockers` | `GET` | Live open research blockers |
| `/api/v1/research/datasets/exploratory/build` | `POST` | Reproducible exploratory Track A feature+target build with leakage & exclusion stats |

## Frontend Integration
- Added `frontend/src/pages/PredictiveResearchPage.tsx` with 6 tabs: **Research Overview**, **Dataset Explorer**, **Feature & Target Explorer**, **Validation Workspace**, **Experiment Registry**, and **Research Blockers**.
- Accessible via **Research Intelligence → Predictive Research (Phase 11.9)**.
- Preserves the entire dark TradingView candlestick terminal, watchlist, screener, market overview, and membership review screens untouched.
