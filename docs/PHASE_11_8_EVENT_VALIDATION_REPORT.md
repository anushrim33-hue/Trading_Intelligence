# Phase 11.8 — Historical Membership Event Validation Report

**Date:** `2026-12-28`  
**Conflict Register:** [`PHASE_11_8_EVENT_CONFLICT_REGISTER.csv`](PHASE_11_8_EVENT_CONFLICT_REGISTER.csv)

## Validation Results Across All `1,125` Events (`2017–2026`)
| Check | Result |
| :--- | ---: |
| Total events audited | `1,125` |
| Unique `event_id`s | `1,125` (`0` duplicates) |
| Missing `historical_isin` | **`0`** |
| Missing `effective_date` | **`0`** |
| `membership_review_status = PENDING_REVIEW` | **`1,125 / 1,125`** (`0` approved, `0` rejected, `0` conflicted) |
| `human_approved = False` | **`1,125 / 1,125`** |
| `registry_accepted = False` | **`1,125 / 1,125`** |
| `identity_status` | `1,009 VERIFIED_IDENTITY` + `116 PASS_DIRECTION_STRICT` |
| `event_type` in Phase 11.5 summary CSV | `514 REMOVAL`, `513 ADDITION`, `2 REVOCATION`, `96` blank (`2025` summary CSV export artifact — logged in conflict register) |

No identity verification was treated as membership approval. All `1,125` events remain `PENDING_REVIEW`.
