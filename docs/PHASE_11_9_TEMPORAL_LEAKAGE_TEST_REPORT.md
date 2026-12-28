# Phase 11.9 — Temporal Leakage Test Report

**Date:** `2026-12-28`  
**Test Suite:** `tests/test_phase11_9_remediation_fingerprints_and_purge.py`

## Tests Verified
1. Phase 11.8 `source_data_fingerprint` preserved unchanged and distinct from all derived fingerprints.
2. Canonical determinism & key-order invariance for feature, target, research dataset, and validation fingerprints.
3. Sensitivity to changed feature lookback, target horizon, source fingerprint, content digest, and validation mode.
4. Exact exchange-calendar boundary verification (`train_target_end_max < val_start` and `val_target_end_max < test_start`) for `purge_days=20`.
5. Fail-closed rejection (`INVALID_INSUFFICIENT_PURGE` / `BLOCKED`) when `purge_days < horizon_days`.
6. Multi-security observation-level purge drops training targets ending on/after `val_start` and validation targets ending on/after `test_start` (`purged_train_target_windows = 2`, `purged_val_target_windows = 1`, `train_val_leak_free = True`, `val_test_leak_free = True`).
7. Remediated APIs return distinct fingerprints and `all_boundaries_verified = True`.
