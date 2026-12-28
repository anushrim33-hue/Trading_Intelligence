# Intraday Scoring Methodology

- Cross-sectional median/MAD normalization clipped to `[-3, +3]` with direction reversal for `lower_is_better`.
- Zero MAD safely yields `NaN`.
- Category score `C_k` = `(sum of available factor contributions) / W_k`.
- **No silent weight redistribution** when factors are missing.
- Composite alpha blocked as `BLOCKED_LOW_COVERAGE` when weighted coverage `< min_coverage`.
- Six independent gates: Data Quality, PIT Integrity, Session Eligibility, Factor Coverage, Liquidity, and Volatility Risk.
