# Local Data Storage

All market and fundamental datasets are gitignored and must come from verified, point-in-time sources in later phases.
**No fabricated market data is stored or committed in this repository.**

- `raw/` — Immutable ingested source files.
- `processed/` — Cleaned, validated, point-in-time Parquet datasets.
- `warehouse/` — DuckDB analytical database files.
