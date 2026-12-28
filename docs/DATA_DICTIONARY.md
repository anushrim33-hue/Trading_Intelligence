# Data Dictionary — Schema Version `1.0.0`

All normalized datasets share the following **Point-in-Time (PIT) Governance Columns**:

| Column | Type | Description |
| --- | --- | --- |
| `observation_date` | `timestamp[UTC]` | Date/time of the market observation or reporting period end. |
| `event_date` | `timestamp[UTC]` | Underlying corporate/financial event or bar date. |
| `available_at` | `timestamp[UTC]` | Earliest timestamp the information was publicly available. Required for PIT queries. |
| `ingested_at` | `timestamp[UTC]` | UTC timestamp when the record entered this system. |
| `source_id` | `string` | Lineage identifier of the upstream data source/adapter. |

## Partition Schemas

| Partition | Track | Relative Path | Frequency | Key Columns | Required Domain Columns |
| --- | --- | --- | --- | --- | --- |
| `positional_daily` | `positional` | `positional/daily` | `1d` | `symbol, timestamp` | `symbol, timestamp, open, high, low, close, volume` + PIT |
| `intraday_1m` | `intraday` | `intraday/bars_1m` | `1m` | `symbol, timestamp` | `symbol, timestamp, open, high, low, close, volume` + PIT |
| `intraday_5m` | `intraday` | `intraday/bars_5m` | `5m` | `symbol, timestamp` | `symbol, timestamp, open, high, low, close, volume` + PIT |
| `benchmarks` | `shared` | `benchmarks` | `1d` | `index_name, timestamp` | `index_name, timestamp, open, high, low, close, volume` + PIT |
| `fundamentals` | `shared` | `fundamentals` | `quarterly` | `symbol, metric_name, event_date, period_type` | `symbol, metric_name, metric_value, period_type` + PIT |
| `corporate_actions` | `shared` | `corporate_actions` | `event` | `symbol, action_type, ex_date` | `symbol, action_type, adjustment_factor, ex_date` + PIT |
| `universe_membership` | `shared` | `universe_membership` | `snapshot` | `index_name, symbol, effective_from` | `index_name, symbol, effective_from, effective_to` + PIT |
| `macro_vix` | `shared` | `macro_vix` | `1d` | `series_name, timestamp` | `series_name, timestamp, value` + PIT |

## Metadata Catalog Tables (PostgreSQL via SQLAlchemy)

- `data_catalog`: `dataset_name`, `partition`, `track`, `provider`, `frequency`, `date_range_start`, `date_range_end`, `symbol_count`, `last_ingestion_at`, `record_count`, `quality_status`, `schema_version`, `storage_path`, `is_synthetic`, `notes`.
- `ingestion_runs`: `run_id`, `dataset_name`, `partition`, `track`, `provider`, `source_id`, `source_uri`, `is_synthetic`, `incremental`, `content_sha256`, `schema_version`, `started_at`, `completed_at`, `rows_read`, `rows_written`, `duplicates_detected`, `quality_status`, `storage_path`, `error_message`.
- `data_quality_issues`: `id`, `run_id`, `dataset_name`, `rule_name`, `severity`, `message`, `affected_count`, `sample_details_json`, `detected_at`.

## Validation Rules (`validation.py`)

| Rule Name | Severity | Check |
| --- | --- | --- |
| `empty_dataset` | `error` | Rejects zero-row datasets. |
| `missing_required_columns` | `error` | Verifies all schema-mandated columns exist. |
| `naive_timestamp_timezone` | `error` | Rejects timezone-naive datetime columns. |
| `missing_timestamps` | `error` | Flags null/unparseable timestamp values. |
| `duplicate_records` | `error` | Detects duplicates on partition `key_columns`. |
| `missing_ohlc_values` | `warning` | Preserves `NaN` values; never fills with zero. |
| `negative_prices` | `error` | Rejects any price `< 0`. |
| `invalid_ohlc_relationship` | `error` | Enforces `high >= max(open, close)`, `low <= min(open, close)`, `high >= low`. |
| `negative_volume` | `error` | Rejects any volume `< 0`. |
| `unexpected_market_session_timestamp` | `error` | Intraday bars must fall within `09:15–15:30 Asia/Kolkata`. |
| `missing_trading_sessions` | `warning` | Flags gaps against expected sessions or optional weekday calendar. |
| `invalid_symbol_mapping` | `error` | Flags symbols absent from an optional allowed set. |
| `invalid_corporate_action_adjustment` | `error` | Rejects missing or `<= 0` adjustment factors. |
| `missing_availability_timestamp` | `error` | Flags rows missing `available_at`. |
| `pit_lookahead_availability` | `error` | Flags rows where `available_at < event_date`. |
| `naive_availability_timezone` | `error` | Rejects timezone-naive `available_at`. |
