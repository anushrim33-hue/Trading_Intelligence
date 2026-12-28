# Intraday Data Architecture (Phase 5 — Track B Only)

Completely isolated under `backend/app/intraday/data/`. Zero imports from `app.positional`.

## Modules
- `schemas.py` — `IntradayInterval` (`1m`/`5m`), `IntradayBarTimestampMode`, validation & catalog schemas
- `instruments.py` — stable `instrument_id`, symbol rename history, listing/delisting preservation
- `timestamps.py` — UTC storage, `Asia/Kolkata` conversion, explicit `bar_start`/`bar_end`, completed-bar PIT filter
- `calendar.py` — NSE trading calendar, holidays, special sessions, interval alignment
- `validation.py` — duplicate, out-of-order, incomplete, missing, OHLCV, volume, and session checks with quarantine
- `universe.py` — survivorship-bias-free historical liquid universe lookup
- `corporate_actions.py` — corporate action provenance model
- `storage.py` — Parquet storage partitioned by `interval`, `instrument`, and `trading_date`, plus DuckDB SQL query helper
- `catalog.py` — independent JSON catalog & ingestion run audit log
- `ingestion.py` — batch & incremental CSV/Parquet ingestion pipeline
