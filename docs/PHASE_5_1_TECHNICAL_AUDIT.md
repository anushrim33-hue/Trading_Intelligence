# Phase 5.1 — Intraday Data Engineering Technical Audit

## Files Inspected
- `backend/app/intraday/data/schemas.py`
- `backend/app/intraday/data/instruments.py`
- `backend/app/intraday/data/timestamps.py`
- `backend/app/intraday/data/calendar.py`
- `backend/app/intraday/data/validation.py`
- `backend/app/intraday/data/universe.py`
- `backend/app/intraday/data/corporate_actions.py`
- `backend/app/intraday/data/storage.py`
- `backend/app/intraday/data/catalog.py`
- `backend/app/intraday/data/ingestion.py`

## Findings & Fixes Applied

| # | Severity | File | Finding | Fix Applied |
| --- | --- | --- | --- | --- |
| 1 | **HIGH** | `timestamps.py` | When an explicit `available_at` column existed with `NaT` rows, `.fillna(bar_end)` silently backfilled missing availability. | Removed silent backfill; preserves `NaT` and marks `is_complete=False` so validation quarantines the row. |
| 2 | **HIGH** | `calendar.py` | `t > close_t` allowed `bar_start == 15:30 IST`, which crosses session close. | Changed to `t >= close_t` so final valid starts are `15:29` (`1m`) and `15:25` (`5m`). |
| 3 | **MEDIUM** | `corporate_actions.py` | Metadata lacked `announcement_date` and `available_at`. | Added optional `announcement_date` and `available_at` fields. Clearly documented as **metadata storage only** (no intraday adjustment calculations yet). |
| 4 | **MEDIUM** | `ingestion.py` | Incremental `rows_written` sums touched trading dates only; unhandled exceptions are not wrapped into failed `IntradayIngestionRecord` rows. | Documented as remaining hardening item. |

## Corporate-Action Implementation Status
- **Metadata storage:** Implemented (`split`, `bonus`, `dividend`, `symbol_change`, `merger`, `delisting` with `ex_date`, `announcement_date`, `available_at`, `adjustment_factor`, `source_id`).
- **Intraday price-adjustment calculations:** **Not implemented yet.**

## Track Isolation Verification
- Zero edits to `backend/app/positional/` or the approved 50-factor registry.
- All Track A / Track B / Shared import isolation tests pass.

## Remaining Limitations
- No live NSE holiday calendar feed or external vendor connector is connected yet.
- No real historical 1m/5m market data is loaded (synthetic temporary test fixtures only).
- **Phase 6 has NOT started.**

## Approval Recommendation
- **Ready for Phase 5 approval**, with the limitations above noted explicitly.
