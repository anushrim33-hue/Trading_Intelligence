# Positional Model Architecture (Phase 3 — Track A Only)

```text
Point-in-time Data -> 50-Factor Features (Phase 2) -> Robust Normalization
  -> Fixed-Weight Baseline (F=25%, M=30%, L=20%, E=10%, G=15%)
  -> Statistical / ML / Pairwise Ranking Models
  -> Cross-sectional Rank & Percentile
  -> Cost-Aware EV + Hard Gate Veto -> PredictionRecord
```

## Modules
- `backend/app/positional/labels/targets.py` — execution-aligned 20-trading-day labels (`t+1` close → `t+21` close)
- `backend/app/positional/models/schemas.py` — `PredictionRecord`, `WalkForwardFold`, `ExpectedValueResult`, dependency/approval enums
- `backend/app/positional/models/validation.py` — purged & embargoed chronological walk-forward splitter, 2-year holdout reservation, `FoldPreprocessor`
- `backend/app/positional/models/metrics.py` — regression, classification, and ranking metrics (accuracy not primary)
- `backend/app/positional/models/expected_value.py` — `EV_net` separating gross and net returns
- `backend/app/positional/models/baselines.py` — `FixedWeightBaselineModel`, `PlainMomentum12_1Baseline`
- `backend/app/positional/models/ml_models.py` — ElasticNet, Logistic Regression, date-grouped Pairwise Ranking, explicit optional guards for LightGBM & XGBoost
- `backend/app/positional/models/pipeline.py` — `build_prediction_records()`
- `backend/app/shared/experiments/registry.py` — shared JSON model/experiment registry (never auto-approves)
