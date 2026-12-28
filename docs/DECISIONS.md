# Architecture Decisions Log

## ADR-001: Modular Monolith Over Microservices
- **Status:** Accepted (Phase 0)
- **Context:** Research-grade dual-track platform maintained by a small team.
- **Decision:** Use a single FastAPI backend and single React + Vite SPA with hard package boundaries enforced by automated tests.

## ADR-002: Strict Isolation of Track A (Positional) and Track B (Intraday)
- **Status:** Accepted (Phase 0)
- **Decision:** `app.positional` and `app.intraday` never import each other; `app.shared` never imports either. Separate Parquet partitions (`positional/daily/` vs `intraday/bars_1m/`, `intraday/bars_5m/`).

## ADR-003: Dual Storage — Parquet/DuckDB + PostgreSQL
- **Status:** Accepted (Phase 1)
- **Decision:** Historical time-series and tabular market datasets live in partitioned Parquet queried analytically via DuckDB. Metadata catalog, ingestion run audit records, and quality issues use SQLAlchemy ORM targeting PostgreSQL (`DATABASE_URL`), with SQLite compatibility for lightweight unit tests.

## ADR-004: UTC Storage & IST Market-Session Validation
- **Status:** Accepted (Phase 1)
- **Decision:** All timestamps are normalized to timezone-aware UTC on ingestion. Intraday NSE regular-session validation converts timestamps to `Asia/Kolkata` and checks `09:15–15:30 IST`.

## ADR-005: Never Silently Fill Missing Prices
- **Status:** Accepted (Phase 1)
- **Decision:** Missing OHLC prices stay `NaN` in Parquet and trigger `missing_ohlc_values` warning issues rather than being replaced with zero or forward-filled automatically.

## ADR-006: Fail-Closed Point-in-Time Filtering
- **Status:** Accepted (Phase 1)
- **Decision:** `filter_as_of()` excludes rows where `available_at` is missing or greater than `as_of`, preventing lookahead bias for fundamentals and universe membership.
