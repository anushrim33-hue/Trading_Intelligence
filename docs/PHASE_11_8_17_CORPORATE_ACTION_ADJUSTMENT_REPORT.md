# Phase 11.8.17 — Corporate-Action Adjustment & Coverage Framework Report

**Date:** `2026-12-28`  
**Core Modules:**
- `backend/app/shared/security_master/corporate_actions.py` *(existing, preserved)*
- `backend/app/shared/data/price_adjustments.py` *(existing, preserved)*
- `backend/app/shared/security_master/eligibility.py` *(added)*

## Coverage Classification Across `8,087` Observed ISINs

| Classification | Count | Allowed for Unadjusted Exploration? | Allowed for Adjusted-Return Modeling? |
| :--- | ---: | :--- | :--- |
| `NOT_YET_INVESTIGATED` | `8,005` | Yes (with limitation label) | **No (`RESEARCH_READY_WITH_LIMITATIONS`)** |
| `IDENTITY_TRANSITION_OBSERVED_NOTICE_PENDING` (`INSUFFICIENT_EVIDENCE`) | `81` | Yes (with warning) | **No (`QUARANTINED`)** |
| `OFFICIAL_NOTICE_FOUND_PENDING_REVIEW` (`ACTION_FOUND_PENDING_VERIFICATION`) | `1` (`TATACOFFEE`) | Yes (with warning) | **No (`RESEARCH_READY_WITH_LIMITATIONS`)** |
| `VERIFIED_ACTION` | `0` | Yes | Yes |
| `NO_ACTION_IDENTIFIED_AFTER_REVIEW` | `0` | Yes | Yes |

## Adjustment Methodology & Guardrails
- **Immutable Raw Data:** Raw `RawPriceBar` records and NSE bhavcopy archives are never mutated.
- **Verified-Only Rule:** `adjust_price_series(...)` skips any action whose `review_status != VERIFIED` or whose `available_at > as_of_utc`.
- **Supported Ratio Formula (`split_bonus_ratio_v1`):**
  - `SPLIT` / `CONSOLIDATION`: multiplier = `ratio_denominator / ratio_numerator`
  - `BONUS` (`A:B`): multiplier = `ratio_denominator / (ratio_denominator + ratio_numerator)`
- **Double-Adjustment Prevention:** Deduplicated by `action_id` and traced via `applied_action_ids` on every derived `AdjustedPriceBar`.
- **Quarantine Enforcement:** `classify_security_eligibility(...)` explicitly quarantines unresolved ISIN transition pairs and blocks uninvestigated ISINs from adjusted-return modeling.
