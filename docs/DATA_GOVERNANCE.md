# Data Governance — Point-in-Time & Quality Policy

## 1. Point-in-Time (PIT) Guarantees

Every dataset distinguishes five timestamps/lineage fields:

1. `observation_date` — When the observation occurred (e.g., quarter end or trading date).
2. `event_date` — Underlying corporate/financial event date.
3. `available_at` — When the record became **publicly available**.
4. `ingested_at` — When our pipeline ingested the record.
5. `source_id` — Which source adapter produced the record.

### Fundamental Data Rule
Financial statements must never become visible to historical queries or models before their `available_at` timestamp. `filter_as_of()` and `resolve_pit_latest()` enforce:
- `available_at` must be non-null (missing availability is strictly excluded).
- `available_at <= as_of` in UTC.
- Validator flags `pit_lookahead_availability` if `available_at < event_date`.

### Historical Universe Membership Rule
`UniverseMembershipService` evaluates membership over `[effective_from, effective_to)` and (by default) enforces `available_at <= as_of`. Backtests must never apply today's Nifty 500 constituents retrospectively.

## 2. Missing Data & Integrity Policy

- Never silently fill missing market prices with `0`.
- Preserve `NaN` values and record a `missing_ohlc_values` warning issue.
- Hard validation errors (`status == "failed"`) prevent writing to Parquet unless explicitly quarantined/overridden by the caller (`write_on_error=True`).
- Every ingestion run computes a deterministic `content_sha256` fingerprint and stores an immutable audit row in `ingestion_runs`.

## 3. Track Separation

- Track A (`positional/daily`) and Track B (`intraday/bars_1m`, `intraday/bars_5m`) live in separate physical Parquet directories and carry distinct `track` metadata in the Data Catalog.
- `ParquetStorageManager` verifies on initialization that positional and intraday partition paths cannot overlap.
