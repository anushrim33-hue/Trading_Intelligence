# Phase 11 — Research Readiness Audit

**Date:** 2026-12-28  
**Project:** Trading Intelligence System (`C:\Users\anuss\.gemini\antigravity\scratch\trading-intelligence-system`)  
**Baseline:** Phases 0–10.3.1 complete (`146 passed, 0 skipped`, frontend build clean, PostgreSQL 16.16 & Redis 7 live-verified).

---

## 1. Local Data Inventory (Verified on Disk)
`data/` currently contains **zero historical market data files**:
- `data/README.md`
- `data/raw/.gitkeep`
- `data/processed/.gitkeep`
- `data/warehouse/.gitkeep`
- `data/workspace/tis_workspace.sqlite`

---

## 2. Factor Registry Readiness (Verified from Code)

### Track A — Positional (`F01–F50`, `backend/app/positional/factors/registry.py`)
- **Total factors:** `50` (approved identity & weights: Fundamental `25%`, Momentum `30%`, Risk/activity `20%`, Events `10%`, Macro `15%`).
- **Zero-weight gates (9):** `F01`, `F29`, `F30`, `F32`, `F46`, `F47`, `F48`, `F49`, `F50`.
- **Specialist-data factors (10):** `F31`, `F32`, `F33`, `F34`, `F35`, `F36`, `F37`, `F39`, `F40`, `F42`.
- **Formula approval status:** `50 / 50` currently marked `PROPOSED_PENDING_REVIEW` (identity & weights are `APPROVED`).
- **Factor 35 caveat:** Preserved (matched call/put IV spread is not a put-call parity deviation).

### Track B — Intraday (`I01–I50`, `backend/app/intraday/alpha/registry.py`)
- **Total factors:** `50` (isolated from Track A).
- **OHLCV-sufficient (41):** Computable once real 1m/5m bars are ingested.
- **Specialist non-OHLCV (9):** `I17`, `I18`, `I19`, `I20`, `I29`, `I30`, `I31`, `I32`, `I33` (require L1/L2 order book, bid/ask, or trade-level tick data; return `NOT_AVAILABLE` when absent).

---

## 3. Requirement Classification Matrix

| Area | Requirement | Classification | Evidence / Notes |
|---|---|---|---|
| Shared Data | CSV / Parquet ingestion adapters | `IMPLEMENTED` | `backend/app/shared/data/adapters.py`, `ingestion.py` |
| Shared Data | DuckDB + Parquet warehouse | `IMPLEMENTED` | `backend/app/shared/data/storage.py` (SQL-identifier validated) |
| Shared Data | Point-in-time & `available_at` semantics | `IMPLEMENTED` | `bar_start`, `bar_end`, `daily_session`, `unknown` fails closed |
| Shared Data | Security master & historical universe lookup | `IMPLEMENTED` | `backend/app/shared/security_master/universe.py` |
| Shared Data | PostgreSQL + Redis + Alembic infra | `IMPLEMENTED` | Live-verified in Phase 10.3.1 |
| Track A Data | Historical Nifty 500 constituents (incl. delisted) | `BLOCKED` | No licensed dataset ingested into `data/` |
| Track A Data | Daily OHLCV + corporate actions | `BLOCKED` | No licensed dataset ingested |
| Track A Data | Nifty 500 TRI & Nifty 50 benchmarks | `BLOCKED` | No licensed dataset ingested |
| Track A Data | Point-in-time fundamentals (with filing dates) | `BLOCKED` | No licensed dataset ingested |
| Track A Data | India VIX & macro series | `BLOCKED` | No licensed dataset ingested |
| Track A Data | Specialist feeds (SLB, short interest, options IV/OI, PIN, insider, NLP, credit spreads) | `MISSING` | Required for `F31–F37, F39, F40, F42` |
| Track B Data | Historical 1m / 5m OHLCV bars | `BLOCKED` | No licensed dataset ingested |
| Track B Data | Verified NSE holiday & special-session calendar | `PARTIALLY_IMPLEMENTED` | Calendar logic exists; official multi-year holiday file not ingested |
| Track B Data | Order book / bid-ask / tick feeds | `MISSING` | Required for `I17–I20, I29–I33` |
| Engines | Positional 50-factor engine | `IMPLEMENTED` | Unit-tested on synthetic fixtures; empirical run blocked on data |
| Engines | Intraday 50-factor engine & 15/30/60m labels | `IMPLEMENTED` | Unit-tested on synthetic fixtures; empirical run blocked on data |
| ML Models | ElasticNet / Logistic / Pairwise ranking | `IMPLEMENTED` | `scikit-learn` installed and tested |
| ML Models | LightGBM / XGBoost / HMM | `PARTIALLY_IMPLEMENTED` | Explicit unavailable guards; optional packages not installed |
| Governance | Walk-forward, purged CV, DSR, CSCV PBO, bootstrap, FDR | `IMPLEMENTED` | Phase 9–9.2 verified on synthetic series |
| Dashboard | Research visibility (`SOFTWARE VERIFIED` vs `DATA VERIFIED` / `HOLDOUT`) | `PARTIALLY_IMPLEMENTED` | Basic terminal built; empirical IC/decay/walk-forward charts await real data |
| Empirical Validation | Real out-of-sample backtest & factor IC study | `BLOCKED` | Cannot run until licensed historical datasets are ingested |

---

## 4. Technical Dependencies & Key Blockers
1. **Primary Blocker:** No licensed historical Indian equity datasets (`Nifty 500` constituents, daily OHLCV, TRI, fundamentals, corporate actions, intraday 1m/5m) have been procured or ingested.
2. **Formula Sign-Off:** All 50 positional factor formulas remain `PROPOSED_PENDING_REVIEW` and should receive explicit human review before empirical claims.
3. **Optional Libraries:** `lightgbm`, `xgboost`, and `hmmlearn` are not installed (not required for baselines/ElasticNet/Logistic).
4. **Statutory Cost Verification:** `SimulatedCostSchedule` uses placeholder research rates (`research-placeholder-v1`) requiring verification against current NSE/SEBI circulars before net-of-cost empirical conclusions.
