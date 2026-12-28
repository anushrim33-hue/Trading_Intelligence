# Market Regime Methodology

Supports probabilistic rule-based snapshots (`classify_regime_snapshot`), Gaussian Mixture Models (`fit_probabilistic_gmm_regimes`), and standardized K-Means (`fit_kmeans_regimes`). Expresses explicit `UNCERTAIN` states when inputs are missing or top posterior probability `< 0.60`, and flags `is_transition=True` on regime changes.
