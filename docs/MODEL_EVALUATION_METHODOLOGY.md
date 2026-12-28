# Model Evaluation Methodology

Accuracy is **not** used as the primary metric.

- **Regression:** Spearman rank IC, Pearson IC, IC IR (`mean(daily_IC)/std(daily_IC)`), MAE, RMSE, decile spread.
- **Classification:** Brier score, log loss, Expected Calibration Error (ECE), MCC, precision, recall.
- **Ranking:** NDCG, within-date pairwise ranking accuracy, top-decile mean realized return.
- **Required Baselines:** (1) Nifty 500 TRI benchmark, (2) Plain 12–1 momentum (`PlainMomentum12_1Baseline`), (3) Fixed-weight 50-factor score (`FixedWeightBaselineModel`).
- **Cost-Aware EV:** `EV_net = p * mean_positive_return - (1 - p) * mean_absolute_negative_return - round_trip_cost`. Positive gross return alone never marks a prediction actionable.
