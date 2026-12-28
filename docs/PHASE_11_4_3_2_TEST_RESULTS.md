# Phase 11.4.3.2 — Test Results

**Date:** `2026-12-28` | **Python:** `3.13.17` | **pytest:** `9.2.0`

- **Full backend suite (`python -m pytest -q`):** **`156 passed, 1 skipped, 49 warnings in 20.66s`**
  - Skipped (`1`): `tests/test_phase10_3_postgres.py` (`TEST_POSTGRES_URL` unset in this shell — reported honestly as `SKIPPED`, not `PASSED`).
  - Warnings (`49`): `44` SQLite Python 3.12+ datetime adapter `DeprecationWarning`, `3` Alembic `path_separator` `DeprecationWarning`, `2` sklearn `LogisticRegression` `C` `FutureWarning`.
- **Architecture isolation:** `tests/test_architecture_isolation.py` → **`3 passed`**.
- **Phase 11.4.2.2 reconciliation suite (`python -m pytest backend/tests/test_phase_11_4_2_2_reconciliation.py -v`):** **`2 passed in 0.07s`**.
- **Frontend:** Not modified, not rebuilt.
