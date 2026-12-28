# Factor Data Requirements & Specialist Datasets

## Standard Datasets (Phase 1 Schemas)
- `positional_daily` — daily OHLCV (`symbol`, `timestamp`, `high`, `close`, `volume`, `available_at`)
- `benchmarks` — `NIFTY_500_TRI`, `NIFTY_50` daily closes
- `fundamentals` — point-in-time TTM metrics (`ttm_eps`, `book_value_per_share`, `ttm_fcf`, `market_cap`, `ttm_ebitda`, `enterprise_value`, `ttm_revenue`, `ttm_revenue_prev_yr`, `ttm_net_income`, `avg_equity`, `ttm_nopat`, `invested_capital`, `ttm_gross_profit`, `total_assets`, `ttm_operating_income`, `ttm_cfo`, `total_debt`, `total_equity`, `ttm_ebit`, `ttm_interest_expense`)
- `macro_vix` — India VIX daily series
- `universe_membership` — historical `[effective_from, effective_to)` constituent spans
- `earnings_events` — `actual_eps`, `consensus_eps`, `surprise_std` (for `F38`)

## Specialist Datasets (Return `NOT_AVAILABLE` When Absent)
Never fabricated or replaced with random proxies:

| Factor | Specialist Dataset | Required Fields |
| --- | --- | --- |
| `F31` Order-flow Imbalance (`3.0%`) | `specialist_order_flow` | `buy_volume`, `sell_volume` |
| `F32` Market Impact / Kyle's Lambda (`0.0%`, execution gate) | `specialist_order_flow` | `price_change`, `signed_order_flow` |
| `F33` Short Interest / Days-to-cover (`1.5%`) | `specialist_short_interest` | `short_interest_shares`, `float_shares` |
| `F34` Securities-lending Fee Premium (`1.5%`) | `specialist_securities_lending` | `borrow_fee_bps` |
| `F35` Matched Call/Put IV Spread* (`1.0%`) | `specialist_options` | `call_iv`, `put_iv`, `strike`, `expiry` |
| `F36` Volatility Smirk / Options OI Shift (`1.0%`) | `specialist_options` | `put_oi`, `call_oi`, `call_iv`, `put_iv` |
| `F37` PIN (`1.0%`) | `specialist_microstructure_pin` | `alpha_arrival`, `mu_informed`, `eps_buy`, `eps_sell` |
| `F39` Opportunistic vs Routine Insider Trades (`3.0%`) | `specialist_insider_transactions` | `transaction_type`, `value`, `market_cap` |
| `F40` Earnings-call Tone / Q&A Divergence / Guidance (`3.0%`) | `specialist_earnings_nlp` | `sentiment_score` |
| `F42` Credit Spreads / Excess Bond Premium (`2.0%`) | `specialist_credit_spreads` | `credit_spread_bps` |

*\*F35 Caveat: The matched call/put IV spread is not a put-call parity deviation.*
