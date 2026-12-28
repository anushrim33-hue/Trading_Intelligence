# Phase 11.6 — Test Results

**Date:** `2026-12-28`

| Command | Result | Duration |
| :--- | :--- | ---: |
| `python -m pytest tests/test_phase11_6_bhavcopy_normalizer.py -v` | **`3 passed, 0 failed`** | `0.29s` |
| `python -m pytest backend/tests/test_phase_11_4_2_2_reconciliation.py -v` | **`2 passed, 0 failed`** | `0.05s` |
| `python -m pytest -q` (full backend suite) | **`162 passed, 1 skipped, 49 warnings`** | `21.68s` |

## Skipped Test Note
- `tests/test_phase10_3_postgres.py`: `1 skipped` because `TEST_POSTGRES_URL` is unset in the local test environment (reported honestly as `SKIPPED`, not `PASSED`).

## Combined Total
- **`164 passed, 1 skipped, 0 failed`** (162 from `testpaths = ["tests"]` + 2 from `backend/tests/test_phase_11_4_2_2_reconciliation.py`).
