# Phase 6.1 — Intraday Alpha Engine Technical Audit

## Critical / High Findings Discovered & Fixed

| # | Severity | File & Function | Defect | Fix Applied |
| --- | --- | --- | --- | --- |
| 1 | **HIGH** | `backend/app/intraday/labels/horizons.py` (`build_intraday_horizon_labels`) | When `index_bars_df` was supplied and a benchmark bar was missing, `np.where` silently fell back to raw `gross_return` as `excess_return`. | When `has_benchmark` is `True`, missing benchmark bars now strictly produce `NaN` `excess_return` and `net_return`. |
| 2 | **HIGH** | `backend/app/intraday/labels/horizons.py` (`build_intraday_horizon_labels`) | Row-based `.shift(-1)` / `.shift(-(1+h))` jumped past missing intermediate bars inside a session. | Added strict `exact_timing` check (`entry - signal == interval` and `exit - entry == horizon_minutes`); mismatched gaps emit `NaN`. |
| 3 | **HIGH** | `backend/app/intraday/alpha/momentum.py` (`compute_intraday_momentum_factors`) | `session_vwap` (`I04`, `I05`), opening range (`I06`), and `session_high` (`I10`) accumulated across all rows passed in `bars_df` instead of scoping to the latest `trading_date`. | Scoped `I04`, `I05`, `I06`, and `I10` strictly to the latest `trading_date` session slice. |

## Tests Added (`tests/test_phase6_1_audit.py`)
- `test_horizons_missing_bar_gap_returns_nan_not_shifted_horizon`
- `test_horizons_missing_benchmark_does_not_fallback_to_raw_gross_return`
- `test_momentum_vwap_is_scoped_to_latest_session_only`
- `test_scoring_no_silent_redistribution_and_zero_mad_safety`

## Track Isolation Verified
Zero edits to `backend/app/positional/`, approved positional 50-factor registry, positional labels, or positional backtesting.

## Remaining Limitations
- Specialist L1/L2 quote, tick, and multi-day seasonal factors (`I17–I20`, `I29–I33`, `I43–I44`) remain `NOT_AVAILABLE` until those feeds exist.
- No real historical 1m/5m market data loaded; synthetic temporary fixtures only.
- **Phase 7 has NOT started.**
