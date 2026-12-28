# Intraday Risk Architecture (Phase 7 — Track B Only)

All intraday risk modules live under `backend/app/intraday/risk/` and are completely isolated from Track A (`app/positional/`):
- `schemas.py`, `config.py`
- `volatility.py` (realized vol, ATR%, spike scaling)
- `liquidity.py` (dollar volume, relative volume, participation, spread)
- `position.py` (instrument, simultaneous positions, gross/net, sector, correlation, daily loss, drawdown)
- `sizing.py` (6 independent sizing methods)
- `kill_switch.py` (`ACTIVE` → `WARNING` → `HALTED` / `MANUAL_RESET_REQUIRED` + append-only audit log)
