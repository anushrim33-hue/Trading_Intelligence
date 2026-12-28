# Intraday Execution Methodology (`execution/`)

- **Next-eligible-bar simulation only** — no same-bar fills and no future bar leakage.
- Supports `MARKET` and `LIMIT` orders, partial fills constrained by `max_participation`, cancellations (limit not reached), and rejections (illiquid/invalid bars).
- Deterministic lifecycle (`ENTER`, `HOLD`, `ADD`, `REDUCE`, `EXIT`, `SKIP`) with hard risk/session overrides.
- Zero live broker connectivity or real-money order placement.
