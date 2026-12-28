# Intraday Data Quality Engine

Validation splits every batch into `(valid_df, quarantined_df, IntradayValidationReport)`. Missing prices and volumes are **never** silently filled.

Checks enforced:
- `missing_required_columns`
- `duplicate_bars` (quarantined)
- `out_of_order_bars` (warning)
- `incomplete_bars` (quarantined)
- `missing_prices` / `non_positive_prices` (quarantined)
- `invalid_ohlc_relationship` (quarantined)
- `invalid_volume` (quarantined)
- `invalid_session_or_alignment` (quarantined)
- `missing_bars` relative to `NSETradingCalendar` (optional warning check)
