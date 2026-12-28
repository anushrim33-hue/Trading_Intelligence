# Phase 11.5 — Corporate Action Audit

**Date:** `2026-12-28` | **Status:** **`PARTIAL`**

- **Existing schema (`backend/app/shared/data/schemas.py`, `CORPORATE_ACTIONS` v1.0.0):** Preserves `symbol`, `action_type`, `adjustment_factor`, `ex_date`, and `PIT_COLUMNS` (`observation_date`, `event_date`, `available_at`, `ingested_at`, `source_id`).
- **Missing fields (backward-compatible v1.1.0 extension proposed in Phase 11.4.3.2):** `corporate_action_id`, `isin`, `resulting_isin`, `announcement_date`, `publication_timestamp`, `effective_date`, `record_date`, `source_url`, `source_page_ref`, `source_sha256`, `verification_status`, `human_review_status`.
- **Carried-over open defect:** **`TATACOFFEE` (`INE493A01027`) `NSE/CML/60172` (`2024-01-09`)** raw suspension PDF remains unarchived locally (**`MEDIUM`, `OPEN_DOCUMENTED`**).
- **Full 10-year price-adjustment factors (splits, bonuses, rights, demergers):** **`NOT_YET_ACQUIRED`**.
- Index membership events remain strictly separated from corporate actions.
