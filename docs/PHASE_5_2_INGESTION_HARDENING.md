# Phase 5.2 — Intraday Ingestion Hardening

## Bugs Found & Fixed
1. **Granular row accounting missing (`schemas.py`, `storage.py`, `ingestion.py`):**
   - Added `rows_received`, `rows_validated`, `rows_rejected`, `rows_inserted`, `rows_updated`, `rows_skipped_duplicates`, `partial_failure`, and `failed_stage` to `IntradayIngestionRecord`.
   - Added `write_partitioned_detailed()` in `storage.py` using atomic temp-file + `os.replace()` writes so failed writes never corrupt existing Parquet partitions.
2. **Unhandled ingestion exceptions not recorded (`ingestion.py`):**
   - Wrapped `read`, `normalize`, `validate`, and `write` stages in structured `try/except` logging.
   - Records a failed `IntradayIngestionRecord` with `failed_stage` and contextual `error_message` into `IntradayCatalog`.
   - Preserves existing valid partitions intact on failure.

## Files Modified / Added
- `backend/app/intraday/data/schemas.py`
- `backend/app/intraday/data/storage.py`
- `backend/app/intraday/data/ingestion.py`
- `tests/test_phase5_2_ingestion_hardening.py` (new)
- `docs/PHASE_5_2_INGESTION_HARDENING.md` (new)

## Track Isolation
Zero changes to `backend/app/positional/`, the approved 50-factor registry, positional labels, or positional backtesting.

## Remaining Limitations
- No external vendor connectors or real historical 1m/5m market data loaded yet.
- **Phase 6 has NOT started.**
