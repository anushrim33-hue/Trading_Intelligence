# Intraday Position Sizing (`risk/sizing.py`)

Six independent methods:
1. `fixed_fractional_risk`
2. `atr_based` (`stop_loss_distance = 2 * ATR`)
3. `volatility_targeted`
4. `equal_risk`
5. `risk_budget`
6. `liquidity_constrained`

All methods enforce capital, max per-instrument exposure, participation limit, and lot-size rounding; missing/invalid inputs reject safely with `quantity = 0`.
