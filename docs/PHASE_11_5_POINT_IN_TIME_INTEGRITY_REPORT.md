# Phase 11.5 — Point-in-Time Integrity Report

**Date:** `2026-12-28`

- **ISIN-primary identity:** Enforced across `SecurityIdentityRegistry`, `HistoricalUniverseRegistry`, and `reconstruct_historical_universe`.
- **Half-open intervals:** `[effective_from, effective_to)` verified in `tests/test_phase11_5_reconstruction.py` (`pre` vs `post` exact boundary tests).
- **Availability timestamps:** UTC `available_at` enforced on both anchor snapshot records and verified change events (`enforce_availability=True` by default).
- **Look-ahead / survivorship safeguards:** Synthetic anchors rejected unless `allow_synthetic=True`; `PENDING_REVIEW` / `REJECTED` / `CONFLICTED` events rejected from active membership; missing price observations never inferred as delistings.
- **Target definition preserved unchanged:** Signal after close `t`, entry close `t+1`, exit close `t+21`, excess return vs **Nifty 500 TRI**.
