# Phase 9.1 — Independent Governance Audit & Validation Hardening

## 1. Defects Discovered & Fixes Applied

| # | Severity | File | Defect | Fix Applied |
| --- | --- | --- | --- | --- |
| 1 | **HIGH** | `governance/model_approval.py` | Missing cross-track guard (`require_track`), holdout-exposure blocker, and empty-metrics blocker on `APPROVED_FOR_PAPER_TRADING`. | Added `require_track()`, `holdout_exposed=True` rejection, and empty `metrics` rejection. |
| 2 | **HIGH** | `governance/validation_engine.py` | No single fail-closed orchestration tying DataIntegrityGate → DSR/Bootstrap/PBO → Cost Stress → ValidationReport. | Added `run_governance_validation_pipeline()`. |
| 3 | **MEDIUM** | `governance/factor_validation.py` | No batch factor IC/FDR runner distinguishing unavailable specialist factors. | Added `validate_factor_batch()` using Benjamini-Hochberg FDR and explicit `NOT_AVAILABLE` / `INSUFFICIENT_DATA` statuses. |
| 4 | **MEDIUM** | `governance/statistical_tests.py` | `bonferroni_adjust` / `benjamini_hochberg_fdr` did not reject invalid `NaN`/`<0`/`>1` p-values. | Added `_validate_p_values()` raising `ValueError`. |

## 2. Mathematical Honesty Note
- `estimate_pbo()` implements a simplified paired IS-winner-vs-OOS-median approximation (not full CSCV over all $\binom{S}{S/2}$ partitions).
- `compute_deflated_sharpe_ratio()` adjusts for sample size, skewness, excess kurtosis, and `num_trials` (expected max Sharpe approximation).

## 3. Holdout Policies
- **Track A (Positional):** preserves latest `504` trading days (~2 years) untouched.
- **Track B (Intraday):** separate chronological session-based holdout policy (never mixed with Track A).

## 4. Remaining Limitations
- Standalone strategy-validation and pattern-validation batch runners on real historical data belong to live research onboarding once licensed datasets are loaded.
- **Zero models approved for paper trading.**
- **Phase 10 has NOT started.**

## 5. Approval Recommendation
- **Ready for Phase 9 approval**, with real-market data onboarding remaining the prerequisite for empirical validation.
