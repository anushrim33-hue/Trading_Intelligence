# Scoring Methodology (Track A — Positional)

## 1. Cross-Sectional Robust Normalization
For each factor on a single `observation_date`:

$$z = \operatorname{clip}\!\left(\frac{x - \operatorname{median}(x)}{1.4826 \cdot \operatorname{MAD}(x)},\; -3,\; 3\right)$$

- Zero `MAD` safely yields `NaN` and records the affected group in `NormalizationMetadata.zero_mad_groups`.
- `lower_is_better` factors are sign-reversed (`z = -z`).
- Sector-relative normalization applies when `sector_relative=True` and a `sector_map` is supplied (falling back to the universe cross-section for undersized sectors).
- Positional and intraday datasets are never normalized together.

## 2. Weighted Category & Composite Scoring
$$S = 0.25F + 0.30M + 0.20L + 0.10E + 0.15G$$

- Individual factor contribution = `original_weight * normalized_z`.
- Category score `C_k` = `(sum of available factor contributions in category k) / W_k`.
- **No silent renormalization:** missing factors reduce `available_weight` and `coverage_pct`.
- If `available_weight / 1.0 < min_coverage` (default `0.60`), status is `BLOCKED_LOW_COVERAGE` and `composite_score` is `None`.

## 3. Hard Control Gate Veto
All 9 zero-weight gates (`F01`, `F29`, `F30`, `F32`, `F46`, `F47`, `F48`, `F49`, `F50`) are excluded from scoring factors and evaluated separately. If any hard gate returns `FAIL`, `score_status` becomes `BLOCKED_HARD_GATE` and `composite_score` is set to `None` regardless of the raw composite score.
