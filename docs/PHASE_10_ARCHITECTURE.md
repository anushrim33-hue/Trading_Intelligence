# Phase 10 — Architecture

## Overview
Phase 10 unifies Phases 0–9 into a research workspace and paper-trading terminal without modifying Track A's approved 50-factor registry, Phase 7 risk controls, or Phase 9 governance rules.

## Layer Separation
1. **Frontend (`frontend/src/`)**: React 18 + Vite 6 + TypeScript + Recharts + Lucide React dark institutional terminal with 15 sidebar sections.
2. **API Layer (`backend/app/api/`)**: Thin FastAPI routes delegating all state and validation to services initialized in `app/api/deps.py`.
3. **Shared Workspace Services (`backend/app/shared/`)**:
   - `db/paper_models.py` — Unified SQLAlchemy ORM tables sharing `Base` from `db/models.py`.
   - `paper_trading.py` — Virtual paper account engine, cash ledger, server-side risk checks, simulated fills, cost breakdown, kill switch, and portfolio snapshots.
   - `db/workspace_repo.py` — Experiments, backtest runs, governance decisions, audit events, and preferences.
4. **Domain Engines (Read-only Integration)**:
   - Track A: `app.positional.factors.registry.DEFAULT_REGISTRY`, `app.positional.portfolio.strategies.STRATEGY_SPECS`.
   - Track B: `app.intraday.alpha.registry.INTRADAY_FACTOR_SPECS`.
   - Shared Intelligence: `app.patterns.registry.PATTERN_METADATA_TABLE`, `app.governance.model_approval.ModelGovernanceRegistry`.

## Strict Track Isolation
`app.shared` does not import `app.positional` or `app.intraday`. Track A and Track B remain isolated across APIs, UI selectors, and paper account `track` fields.
