# Intraday Factor Formulas (`1.0.0-proposed`)

All OHLCV-sufficient factors compute strictly from completed intraday bars (`is_complete == True AND bar_end <= as_of AND available_at <= as_of`). Tick/L1/L2 quote factors (`I17–I20`, `I29–I33`) and multi-day seasonal profiles (`I43–I44`) return explicit `NOT_AVAILABLE` when required inputs are absent — zero fabricated proxies. See `backend/app/intraday/alpha/registry.py` for the authoritative 50-entry table.
