# Phase 11.8.14 — Test Report

**Date:** `2026-12-28`

| Command | Result | Duration |
| :--- | :--- | ---: |
| `python -m pytest -q` (full backend suite) | **`189 passed, 1 skipped, 54 warnings`** | `25.09s` |
| `npm run build` (`frontend/`: `tsc --noEmit && vite build`) | **`PASS` (`2,677` modules transformed)** | `6.34s` |
| Phase 11.8.8 live host PostgreSQL *(recorded `2026-12-28`)* | **`9 / 9 checks PASS` + `2 / 2 pytest PASS`** | — |

## Skipped Test Justification
- `tests/test_phase10_3_postgres.py`: `1 skipped` inside sandbox (`TEST_POSTGRES_URL` unset; verified live on host PostgreSQL in Phase 11.8.8).
