# Phase 11.8 — Baseline Audit

**Date:** `2026-12-28`

## Verified Existing Assets (Post Phase 11.7 `FULL PASS`)
- **Official NSE daily bhavcopies (`2017-01-02` → `2026-12-24`):** `2,474 / 2,474` ZIPs (`5,853,501` clean + `217` `T0` rows = `5,853,718` raw).
- **Official Nifty 500 TRI (`2017-01-02` → `2026-12-24`):** `2,474 / 2,474` exact aligned dates.
- **Official NSE CMTR Holiday Circulars (`2017–2026`):** `10 / 10` PDFs archived immutably.
- **Security Master (`backend/app/shared/security_master/`):** `identity.py`, `historical_universe.py`, `evidence_ingestion.py`, `reconstruction.py`, `universe.py`.
- **Reconstitution Events:** `1,125` events (`2017–2026`), all `PENDING_REVIEW`, `0` approved, `0` accepted into `HistoricalUniverseRegistry`.
- **Corporate-Action Gap Identified:** Track B intraday had `backend/app/intraday/data/corporate_actions.py`, but Track A had no shared corporate-action integrity schema, and `TATACOFFEE` circular `NSE/CML/60172` PDF was missing locally.
