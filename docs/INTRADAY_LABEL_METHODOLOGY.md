# Intraday Label Methodology (`labels/horizons.py`)

- Supported horizons: **15, 30, and 60 minutes** on `1m` or `5m` bars.
- Signal timestamp: completed bar end `t`.
- Earliest eligible entry: **next bar close** (`t + interval`), preventing same-bar lookahead.
- Grouped strictly by `(symbol, trading_date)` so labels never cross overnight boundaries.
- Outputs `gross_return`, `benchmark_return`, `excess_return`, `net_return` (after configurable `round_trip_cost`), `y_outperform`, and `label_available_at = exit_timestamp`.
