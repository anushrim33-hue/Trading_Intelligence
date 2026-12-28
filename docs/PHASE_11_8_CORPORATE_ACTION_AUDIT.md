# Phase 11.8 — Corporate-Action Integrity Audit

**Date:** `2026-12-28`

## Implementation Added
- **`backend/app/shared/security_master/corporate_actions.py`** (Track A shared, strictly independent from Track B `intraday/data/corporate_actions.py`).
- Supports all required fields: `action_id`, `isin`, `symbol_at_event`, `action_type` (`SPLIT`, `BONUS`, `RIGHTS`, `DIVIDEND`, `MERGER`, `AMALGAMATION`, `DEMERGER`, `SYMBOL_CHANGE`, `ISIN_CHANGE`, `DELISTING`, `SUSPENSION`, `OTHER`), `announcement_date`, `available_at` (UTC), `ex_date`, `record_date`, `effective_date`, `payment_date`, `ratio_or_terms`, `resulting_isin`, `source_doc_id`, `source_url`, `source_sha256`, `review_status`, `reviewer_identity`, `supersedes_action_id`, `notes`.
- **Guards enforced:** non-empty `source_sha256`, unique `action_id`, mandatory `reviewer_identity` for `VERIFIED` records, strict `available_at <= as_of` PIT filtering, supersession filtering.

## Coverage Gap
- Bulk 10-year (`2017–2026`) normalized corporate-action adjustment ledger for all `8,087` observed ISINs is **`NOT_YET_ACQUIRED`**. Unadjusted bhavcopy prices remain **ineligible** for model training.
