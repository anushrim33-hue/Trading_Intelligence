# Phase 11.4.3.1 — Test Results

**Date:** `2026-12-28`  
**Python:** `3.13.17` | **pytest:** `9.2.0`

---

## 1. Full Backend Test Suite (`python -m pytest -q`)

- **Result:** **`156 passed, 1 skipped, 49 warnings in 20.97s`**
- **Exit Code:** `0`
- **Skipped (`1`):** `tests/test_phase10_3_postgres.py` — live PostgreSQL round-trip skipped because `TEST_POSTGRES_URL` is unset in this shell.
- **Warnings (`49`):**
  - `44` × `sqlalchemy` / `sqlite3` `DeprecationWarning` (Python 3.12+ default datetime adapter)
  - `3` × `alembic` `DeprecationWarning` (`path_separator` missing in config)
  - `2` × `sklearn` `FutureWarning` (`LogisticRegression` `C` parameter deprecation)
- **Key suites passed:**
  - `tests/test_architecture_isolation.py`: `3 passed`
  - `tests/test_phase11_2_security_master.py`: `4 passed`
  - `tests/test_phase11_3_1_historical_universe.py`: `4 passed`
  - `tests/test_phase11_3_3_evidence_ingestion.py`: `2 passed`
  - `tests/test_phase11_3_8_human_approval.py`: `1 passed`

## 2. Phase 11.4.2.2 Reconciliation Suite

- **Command:** `python -m pytest backend/tests/test_phase_11_4_2_2_reconciliation.py -v`
- **Result:** **`2 passed in 0.06s`**
  - `test_reconciliation_preserves_originals_and_links_revocations` — `PASSED`
  - `test_reconciliation_is_deterministic` — `PASSED`
- **Discovery note:** Lives under `backend/tests/`, outside `pyproject.toml`'s default `testpaths = ["tests"]` (`DEF_11_4_3_1_03`, `LOW`).

## 3. Frontend Build

- Not modified and not rebuilt during this evidence-only audit phase.
