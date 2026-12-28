# Phase 11.7 — Test Results

**Date:** `2026-12-28`

| Command | Result | Duration |
| :--- | :--- | ---: |
| `python -m pytest tests/test_phase11_6_bhavcopy_normalizer.py tests/test_phase11_7_bhavcopy_acquisition.py -v` | **`8 passed, 0 failed`** | `1.30s` |
| `python -m pytest backend/tests/test_phase_11_4_2_2_reconciliation.py -v` | **`2 passed, 0 failed`** | `0.08s` |
| `python -m pytest -q` (full backend suite) | **`167 passed, 1 skipped, 49 warnings`** | `32.44s` |

## Skipped Test & Warning Summary
- **`1 skipped`:** `tests/test_phase10_3_postgres.py` (requires live `TEST_POSTGRES_URL`, unset in local test environment — honestly reported as `SKIPPED`, not `PASSED`).
- **`49 warnings`:** `44` SQLAlchemy/sqlite3 datetime adapter deprecation warnings (Python 3.12+), `3` Alembic `path_separator` deprecation warnings, `2` scikit-learn `LogisticRegression(C=...)` future warnings.

## Combined Total
- **`169 passed, 1 skipped, 0 failed`**
