# Phase 11.8.4 — Test Results

**Date:** `2026-12-28`

| Command | Result | Duration |
| :--- | :--- | ---: |
| `python -m pytest -q` (full backend suite) | **`172 passed, 1 skipped, 49 warnings`** | `16.67s` |

## Focused Tests Included
- `tests/test_phase11_8_4_corporate_actions.py`: `2 passed` (64-char hex SHA-256 rejection, invalid `announcement_date > effective_date` rejection, supersession chain, evidence vs review status separation)
- `tests/test_phase11_8_reconstruction_and_corporate_actions.py`: `3 passed`
- `tests/test_phase11_7_bhavcopy_acquisition.py`: `5 passed`
- `tests/test_phase11_6_bhavcopy_normalizer.py`: `3 passed`
- `tests/test_phase11_5_reconstruction.py`: `3 passed`
- `tests/test_phase11_2_security_master.py`: `4 passed`

## Skipped Test Justification
- `tests/test_phase10_3_postgres.py`: `1 skipped` (`TEST_POSTGRES_URL` unset in local environment).
