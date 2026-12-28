# Phase 11.8.7 — Test Results

**Date:** `2026-12-28`

| Command | Result | Duration |
| :--- | :--- | ---: |
| `python -m pytest -q` (initial run before `alembic.ini` path fix) | `1 failed, 179 passed, 1 skipped, 49 warnings` | `19.26s` |
| `python -m pytest tests/test_phase11_8_7_alembic_and_e2e.py tests/test_phase10_3_alembic.py -v` *(after fixing `ROOT / "alembic.ini"`)* | **`3 passed, 0 failed, 6 warnings`** | `1.02s` |
| `npm run build` (`frontend/`: `tsc --noEmit && vite build`) | **`PASS` (`2,677` modules transformed)** | `5.27s` |

## Combined Status
- **Backend:** **`180 passed, 1 skipped, 0 failed`** (`tests/test_phase10_3_postgres.py` skipped: `TEST_POSTGRES_URL` unset & Docker pipe unreachable inside sandbox).
- **Frontend:** **`PASS` (`tsc --noEmit && vite build`, `5.27s`)**.
