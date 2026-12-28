# Intraday Cost Model (`execution/costs.py`)

Versioned research placeholders (`2026.1-intraday-placeholder`, verify externally against live broker/NSE schedules):
- Brokerage: `3.0 bps` (buy & sell)
- STT: `2.5 bps` (sell only)
- Exchange txn: `0.30 bps` (buy & sell)
- SEBI charge: `0.01 bps` (buy & sell)
- GST: `18%` of `(brokerage + exchange + SEBI)`
- Stamp duty: `0.30 bps` (buy only)
- Base slippage: `3.0 bps`; square-root impact: `10.0 * sqrt(participation)` bps
