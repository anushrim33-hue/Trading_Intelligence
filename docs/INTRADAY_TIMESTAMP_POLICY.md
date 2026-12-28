# Intraday Timestamp Policy

- **Internal storage timezone:** `UTC` (timezone-aware).
- **Exchange timezone:** `Asia/Kolkata` (NSE cash equity regular session `09:15–15:30 IST`).
- **Explicit semantics required:** `bar_start` or `bar_end`. `unknown` fails closed with `ValueError`.
- **Completion time:** for `bar_start`, `bar_end = bar_start + interval` (`+1m` or `+5m`); `available_at >= bar_end` required for `is_complete=True`.
- **No lookahead:** `filter_completed_bars_as_of()` excludes incomplete bars and bars with `bar_end > as_of` or `available_at > as_of`.
