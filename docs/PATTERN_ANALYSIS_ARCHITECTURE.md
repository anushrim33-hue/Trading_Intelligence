# Pattern Analysis Architecture (Phase 8)

- Shared framework under `backend/app/patterns/` (schemas, regime, pattern discovery, factor interactions, signal decay, anomalies, strategy suitability, adaptive suggestions).
- Isolated Track A wrapper: `backend/app/positional/patterns/` (daily / 20d / Nifty 500).
- Isolated Track B wrapper: `backend/app/intraday/patterns/` (1m/5m / 15-30-60m).
- Zero mixing of features, labels, normalization windows, or validation folds.
