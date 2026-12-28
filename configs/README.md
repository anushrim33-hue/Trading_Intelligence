# Configuration Templates

This directory holds non-secret YAML templates for each trading track.
Environment-specific secrets and runtime overrides belong in `.env` (see `.env.example`).

- `positional.example.yaml` — Track A (Nifty 500, daily & fundamental, 20-day horizon).
- `intraday.example.yaml` — Track B (Nifty 100/200 liquid, 1m/5m bars, 15/30/60m horizons).
