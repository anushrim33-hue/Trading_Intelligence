# Transaction Cost Model (`costs.py`)

Versioned, configurable placeholder configuration (`config_version = "2026.1-configurable-template"`, `effective_date = "2026-01-01"`). Do not treat these placeholders as live broker/exchange schedules — verify against active broker and NSE circulars before live research calibration.

| Component | Default Placeholder (bps) | Side |
| --- | ---: | --- |
| Brokerage | 2.0 | buy & sell |
| STT (delivery placeholder) | 10.0 | buy & sell |
| Exchange txn charge | 0.30 | buy & sell |
| SEBI charge | 0.01 | buy & sell |
| GST | 18% of (brokerage + exchange + SEBI) | buy & sell |
| Stamp duty | 1.50 | buy only |
| Slippage | 5.0 | buy & sell |
| Market impact | 3.0 | buy & sell |

Provides `estimate_trade_cost()`, `estimate_round_trip_cost_rate()`, and `compute_breakeven_cost_bps()` without double-counting.
