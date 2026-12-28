# Phase 11.5 — Test Results

**Date:** `2026-12-28` | **Python:** `3.13.17` | **pytest:** `9.2.0`

- **Full backend suite (`python -m pytest -q`):** **`159 passed, 1 skipped, 49 warnings in 20.22s`**
  - New Phase 11.5 synthetic-fixture suite: `tests/test_phase11_5_reconstruction.py` → **`3 passed`** (uses strictly synthetic test fixtures, never real constituents).
  - Architecture isolation: `tests/test_architecture_isolation.py` → **`3 passed`**.
  - Skipped (`1`): `tests/test_phase10_3_postgres.py` (`TEST_POSTGRES_URL` unset — reported as `SKIPPED`, not `PASSED`).
  - Warnings (`49`): `44` SQLite Python 3.12+ datetime adapter `DeprecationWarning`, `3` Alembic `path_separator` `DeprecationWarning`, `2` sklearn `LogisticRegression` `C` `FutureWarning`.
- **Phase 11.4.2.2 reconciliation suite (`python -m pytest backend/tests/test_phase_11_4_2_2_reconciliation.py -v`):** **`2 passed in 0.05s`**.
- **Combined passing total:** **`161 passed, 0 failed, 1 skipped`**.
