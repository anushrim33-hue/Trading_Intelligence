# Phase 11.8.4 — Price Adjustment Readiness Report

**Date:** `2026-12-28`  
**Status:** **`NOT_IMPLEMENTED_RAW_PRICES_IMMUTABLE`**

## Findings
- **Raw NSE bhavcopy prices (`2017–2026`, `2,474` ZIPs):** Strictly **unadjusted and immutable** (`5,853,501` clean rows + `217` `T0` rows).
- **Bulk adjustment engine:** **Not yet implemented** — no split/bonus/rights/demerger/merger adjustment factors are currently applied to raw bhavcopy prices.
- **Safety guarantee:** No unadjusted prices are presented as adjusted, zero double adjustments can occur, and **zero returns are calculated for model training**.
- **Required before model training:** Populate verified corporate-action terms from primary circulars into `CorporateActionRegistry`, then derive a separate versioned adjusted-price Parquet dataset with full `action_id` + SHA-256 provenance.
