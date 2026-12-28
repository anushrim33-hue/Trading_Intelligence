# Validation Architecture (Phase 9 — `backend/app/governance/`)

Track-tagged, research-only validation and governance layer enforcing strict Track A (`positional`) / Track B (`intraday`) separation:
- `schemas.py` — `TrackIdentity`, `ModelLifecycleState`, `DataIntegrityGateResult`, `StressScenarioResult`, `GovernedModelManifest`, `ValidationReport`
- `statistical_tests.py` — DSR, PBO, block bootstrap CI, Bonferroni, Benjamini-Hochberg FDR
- `purged_cv.py` — purged & embargoed K-fold CV, untouched final holdout guard, data-integrity gate
- `cost_stress.py` — cost multiplier, slippage, and delayed execution stress testing
- `model_approval.py` — sequential human-authorized lifecycle state machine & immutable audit log
- `reporting.py` — standardized report separating software correctness from empirical market evidence
