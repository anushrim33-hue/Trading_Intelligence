# Phase 11.8.11 — Test Report

**Date:** `2026-12-28`

| Command | Result | Duration |
| :--- | :--- | ---: |
| `python -m pytest -q` (full backend suite) | **`186 passed, 1 skipped, 52 warnings`** | `33.58s` |
| `npm run build` (`frontend/`: `tsc --noEmit && vite build`) | **`PASS` (`2,677` modules transformed)** | `11.30s` |

## New Phase 11.8.11 Tests (`tests/test_phase11_8_11_pilot.py`)
- `test_pilot_manifest_integrity_and_coverage`: **PASS** (`25` unique events, all `10` years `2017–2026`, both `REVOCATION` events, `25/25` 64-char hex SHA-256, all `PENDING_REVIEW`).
- `test_non_pilot_events_preserved_pending`: **PASS** (`1,100` non-pilot events untouched, total `1,125` `PENDING_REVIEW`).

## Skipped / Prior Live PostgreSQL
- `tests/test_phase10_3_postgres.py`: `1 skipped` inside sandbox (previously verified `2 PASSED, 0 FAILED` live on host PostgreSQL in Phase 11.8.8).
