# Phase 11.4.3.2 — Corporate Action Schema Review

**Inspected File:** `backend/app/shared/data/schemas.py` (`DatasetPartition.CORPORATE_ACTIONS`, lines 193–208)

---

## 1. Current Schema Coverage vs. Institutional Requirements

| Required Field | Current `CORPORATE_ACTIONS` Schema | Gap / Assessment |
| :--- | :--- | :--- |
| `symbol` | **Present** | OK, but ticker-only (insufficient as primary key across renames/demergers). |
| `action_type` | **Present** | OK. |
| `adjustment_factor` | **Present** | OK for splits/bonuses; insufficient alone for composite demerger + amalgamation ratios. |
| `ex_date` | **Present** | Used as `timestamp_column`. |
| `observation_date`, `event_date`, `available_at`, `ingested_at`, `source_id` | **Present** (`PIT_COLUMNS`) | Good PIT foundation (`available_at` distinguishes announcement availability from `ex_date`). |
| `corporate_action_id` | **Missing** | Needed for stable idempotent linking from membership events. |
| `isin` | **Missing** | **Critical gap** for ISIN-primary security master joins. |
| `resulting_isin` | **Missing** | Needed to link spun-off / amalgamated entities without merging distinct ISINs. |
| `announcement_date` / `publication_timestamp` | **Missing** | Distinct from `ex_date` and `event_date`. |
| `effective_date` | **Missing** | Distinct from `ex_date` (e.g., `TATACOFFEE`: NCLT effective `2024-01-01` vs record/suspension `2024-01-15`). |
| `record_date` | **Missing** | Needed for shareholder entitlement tracking. |
| `source_url`, `source_page_ref`, `source_sha256` | **Missing** | Needed for immutable evidence provenance. |
| `verification_status`, `human_review_status` | **Missing** | Needed to enforce human-review governance on corporate actions. |

## 2. Backward-Compatible Extension Proposal (No Migration Executed)

Add the missing fields as **optional nullable columns** (schema version `1.1.0`) in a dedicated future migration phase so existing `1.0.0` datasets remain 100% readable without risky changes now. No code or database migration was performed in Phase 11.4.3.2.
