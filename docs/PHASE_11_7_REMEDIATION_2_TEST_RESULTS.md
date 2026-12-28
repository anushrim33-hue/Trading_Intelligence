# Phase 11.7 — Remediation Round 2 Test Results

**Date:** `2026-12-28`

| Command | Result | Duration |
| :--- | :--- | ---: |
| `python -m pytest -q` (full backend suite) | **`167 passed, 1 skipped, 49 warnings`** | `87.05s` |
| `python -m pytest backend/tests/test_phase_11_4_2_2_reconciliation.py -v` | **`2 passed, 0 failed`** | `0.38s` |
| `python -m pytest tests/test_phase11_6_bhavcopy_normalizer.py tests/test_phase11_7_bhavcopy_acquisition.py -v` *(post `13-Jul-20` fix)* | **`8 passed, 0 failed`** | `0.48s` |
| `cm13JUL2020bhav.csv.zip` direct verification | **`LEGACY_13COL 2001/2001 clean, 0 quarantined, 2020-07-13`** | `<0.1s` |

## Combined Total
- **`169 passed, 1 skipped, 0 failed`** (`tests/test_phase10_3_postgres.py` skips 1 test when `TEST_POSTGRES_URL` is unset — honestly justified).
