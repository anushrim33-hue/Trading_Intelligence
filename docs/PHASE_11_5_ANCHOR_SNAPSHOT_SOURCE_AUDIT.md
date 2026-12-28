# Phase 11.5 — Anchor Constituent Snapshot Source Audit

**Date:** `2026-12-28` | **Status:** **`BLOCKED_AT_ZERO_BUDGET`**

## Findings
- **Official Nifty Indices website (`niftyindices.com`):** Provides **daily current** Nifty 500 constituent CSV snapshots and historical OHLC/TRI/valuation series freely, **but does NOT publish a free historical archive of past Nifty 500 constituent snapshots** with ISINs and weights.
- **Commercial / Licensed Acquisition:** Official point-in-time historical constituent snapshots require a **Data Subscription / Index Licensing agreement** with NSE Indices (`indices@nseids.co.in`) or authorized vendors (Bloomberg, FactSet, LSEG/Refinitiv, MSCI).
- **Governance Enforcement:**
  - **Did NOT** fabricate or backfill an anchor snapshot using today's Nifty 500 list.
  - **Did NOT** substitute unverified third-party/GitHub/Kaggle lists as primary evidence.
  - Real historical Nifty 500 membership reconstruction is honestly marked **`BLOCKED`** pending either (a) a licensed official historical constituent snapshot, or (b) capturing/verifying a dated official snapshot and running human approval forward/backward with complete evidence.
