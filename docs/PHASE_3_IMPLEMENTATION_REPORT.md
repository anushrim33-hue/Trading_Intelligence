# Phase 3 Implementation Report — Positional Predictive Model Engine

## Implemented Models
- `fixed_weight_50_factor_baseline` — **AVAILABLE** (reuses Phase 2 registry, scoring, and gates)
- `plain_momentum_12_1_baseline` — **AVAILABLE**
- `elasticnet_regression` — **AVAILABLE** (`scikit-learn`)
- `logistic_regression` — **AVAILABLE** (`scikit-learn`)
- `pairwise_ranking` — **AVAILABLE** (date-grouped within-date pairs, `scikit-learn`)

## Unavailable Due to Optional Dependencies (Explicitly Reported, Not Substituted)
- `lightgbm_regression` / `lightgbm_classification` — **UNAVAILABLE_DEPENDENCY** (`lightgbm` not installed)
- `xgboost_regression` / `xgboost_classification` — **UNAVAILABLE_DEPENDENCY** (`xgboost` not installed)

## Remaining Limitations
- No real historical Indian equity dataset is loaded yet; all tests use synthetic fixtures only.
- No live model performance or superiority claims are made.
- `lightgbm` and `xgboost` must be installed to execute boosted-tree models.
- PostgreSQL integration remains unverified until tested against a live PostgreSQL instance.
- Phase 4 (strategy/portfolio execution, intraday engine, broker connectivity) has **not** started.
