# Phase 11.8.18 — Historical Data Integrity & Point-in-Time Validation Report

**Date:** `2026-12-28`  
**Validation Suite:** `tests/test_phase11_8_16_to_19_validation.py`

## Validation Summary
| Area | Status | Evidence |
| :--- | :--- | :--- |
| Daily market data archive (`2,474` ZIPs, `4,373,387` EQ rows) | **PASS** | `data/warehouse/nse_daily_eq_cache.parquet` (`2016-12-30` → `2026-12-23`, `0` duplicates, `0` OHLC violations) |
| Source PDF SHA-256 disk integrity (`1,125` events) | **PASS** | `714` exact filename + `411` SHA-256 content match, **`0` missing on disk** |
| Corporate-action PIT visibility (`available_at <= as_of`) | **PASS** | Verified pre-availability queries do NOT apply future splits |
| Unverified CA exclusion | **PASS** | `PENDING_REVIEW` splits never alter adjusted prices |
| Duplicate action / double-adjustment prevention | **PASS** | Passing duplicate action objects yields single application |
| Raw bar immutability | **PASS** | `RawPriceBar.close` verified unchanged after derivation |
| Dataset eligibility gate | **PASS** | `nifty500_ml_training_v1` → **`BLOCKED`**; `nse_eod_exploratory_v1` → **`RESEARCH_READY_WITH_LIMITATIONS`** |
| Reproducibility fingerprinting | **PASS** | Canonical key-sorted SHA-256 `compute_dataset_fingerprint(...)` deterministic |
| Historical Nifty 500 human approvals | **PENDING (honest)** | `1,125 / 1,125` remain `PENDING_HUMAN_REVIEW` (`0` fabricated) |
| ISIN transition primary circulars | **OPEN (honest)** | `41 / 41` remain `UNRESOLVED_PRIMARY_CIRCULAR_PENDING` |

## Timestamp Separation Enforced
- `announcement_date` (publication) vs `ex_date` / `effective_date` vs `available_at` (UTC visibility cutoff) vs `trade_date` (observation).
