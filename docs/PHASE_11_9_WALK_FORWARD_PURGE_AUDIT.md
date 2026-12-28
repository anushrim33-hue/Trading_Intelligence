# Phase 11.9 — Walk-Forward Purge Audit

**Date:** `2026-12-28`  
**Module:** `backend/app/research/walk_forward.py`

## Original Findings
1. `walk_forward.py` did not fail closed if `purge_days < horizon_days`.
2. Fold metadata did not explicitly expose `train_target_end_max`, `val_target_end_max`, purge window start/end dates, or `boundary_check_passed`.
3. There was no observation-level multi-security purge function enforcing `target_end_date < val_start` and `target_end_date < test_start`.

## Remediations Implemented
- **Exact trading-calendar boundary proof:** Uses the official Nifty 500 TRI exchange trading calendar (`NSE_TRADING_CALENDAR_TRI_2017_2026`), never calendar-day approximations.
- **Fail-closed enforcement:** When `purge_days < horizon_days`, every affected fold is marked `boundary_check_passed = False`, `fold_status = "INVALID_INSUFFICIENT_PURGE"`, and `eligibility_status = "BLOCKED"`.
- **Observation-level multi-security purging:** Added `filter_and_purge_fold_observations(...)` retaining training rows only when `target_end_date < fold.val_start` and validation rows only when `target_end_date < fold.test_start`.

## Verified Example (`WF_EXPANDING_01`)
- `train_start`..`train_end`: `2017-01-02` → `2020-01-23` (`756` trading days)
- `train_target_end_max`: **`2020-02-19`**
- `purge_train_val`: `2020-01-24` → `2020-02-19` (`20` trading days)
- `val_start`..`val_end`: **`2020-02-20`** → `2020-08-25` (`126` trading days; `2020-02-19 < 2020-02-20` ✓)
- `val_target_end_max`: **`2020-09-22`**
- `purge_val_test`: `2020-08-26` → `2020-09-22` (`20` trading days)
- `test_start`..`test_end`: **`2020-09-23`** → `2021-03-24` (`126` trading days; `2020-09-22 < 2020-09-23` ✓)
