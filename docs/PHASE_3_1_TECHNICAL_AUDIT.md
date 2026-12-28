# Phase 3.1 — Predictive Engine Technical Audit

## Files Inspected
- `backend/app/positional/labels/targets.py`
- `backend/app/positional/models/schemas.py`
- `backend/app/positional/models/validation.py`
- `backend/app/positional/models/metrics.py`
- `backend/app/positional/models/expected_value.py`
- `backend/app/positional/models/baselines.py`
- `backend/app/positional/models/ml_models.py`
- `backend/app/positional/models/pipeline.py`
- `backend/app/shared/experiments/registry.py`

## Issues Discovered & Severity

| # | Severity | Area | Finding | Resolution |
| --- | --- | --- | --- | --- |
| 1 | **HIGH** | Orchestration (`pipeline.py`) | `pipeline.py` only assembled `PredictionRecord` objects; no end-to-end `train → validate → predict → evaluate` walk-forward loop existed. | Added `run_walk_forward_experiment()` enforcing holdout exclusion, purged/embargoed folds, OOS predictions, and regression/ranking evaluation. |
| 2 | **HIGH** | Governance (`registry.py`) | `ModelRegistry` persisted JSON metadata only; no artifact save/reload methods or production-approval enforcement existed. | Added `save_artifact()`, `load_artifact()`, and `require_approved()` (raises `PermissionError` if `approval_status != "approved"`). |
| 3 | **MEDIUM** | Targets (`targets.py`) | Row-based `.shift(-1)` / `.shift(-21)` shifts past missing sessions on halted stocks, though `aligned_mask` properly sets mismatched rows to `NaN`. | Added explicit regression test (`test_target_missing_session_does_not_misalign_benchmark_dates`). |
| 4 | **MEDIUM** | EV (`expected_value.py`) | Did not reject negative `mean_positive_return` or negative `mean_abs_negative_return` magnitudes. | Added explicit `ValueError` validation. |
| 5 | **LOW** | Dependencies (`ml_models.py`) | `lightgbm` and `xgboost` are not installed (explicitly guarded via `ModelDependencyUnavailableError`, zero silent fallback). `sklearn` 1.10 logs a `FutureWarning` on `LogisticRegression(C=...)`. | Documented; left un-substituted. |

## Tests Added (`tests/test_phase3_1_audit.py`)
- `test_target_missing_session_does_not_misalign_benchmark_dates`
- `test_metrics_small_sample_and_single_class_edge_cases`
- `test_ev_rejects_negative_return_magnitude_inputs`
- `test_registry_artifact_save_reload_and_require_approved_guard`
- `test_end_to_end_walk_forward_experiment_orchestrator`

## Remaining Limitations
- No real historical Indian equity dataset loaded yet; all results are synthetic test fixtures only.
- `lightgbm` and `xgboost` remain unavailable until installed.
- PostgreSQL integration remains unverified (SQLite used for catalog tests).
- `run_walk_forward_experiment()` covers regression/scoring models; adding a paired classification/baseline comparison harness on real data belongs to the research evaluation step once licensed data is loaded.

## Verdict
- **Is the model pipeline genuinely end-to-end?** **Yes** (with `run_walk_forward_experiment()` for chronological purged OOS training, prediction, and evaluation, plus artifact persistence and approval gating).
- **Ready for Phase 3 approval?** **Yes**, with the explicit environment limitations noted above.
- **Phase 4 status:** **NOT started.**
