# PHASE 11.10 — ISIN EVIDENCE ACQUISITION REPORT (`41` PAIRS)

**Date:** `2026-12-28`  
**Source Audit Ledger:** `data/manifests/phase_11_8_16_isin_transitions_audit.json`  
**Database Table:** `ca_investigation_queue` (`41` rows seeded, idempotent)

## Current Counts
| Classification | Count |
| :--- | ---: |
| Total `TIER_1_CRITICAL` ISIN transition pairs investigated/seeded | **`41`** |
| `VERIFIED_PRIMARY_EVIDENCE` | **`0`** |
| `SECONDARY_REFERENCE_ONLY` | **`0`** |
| `INSUFFICIENT_EVIDENCE` *(exchange-observed legs only, primary circular pending)* | **`41`** |
| `CONFLICTING_EVIDENCE` | **`0`** |
| `NOT_FOUND` (explicit failed search logged) | **`0`** |

## Key Governance Invariants Enforced
- Re-running `seed_transition_pairs_from_audit_json(...)` is fully idempotent (`inserted = 0`, `skipped_existing = 41`).
- Downloaded documents always start with `verification_status = "DOWNLOADED_PENDING_REVIEW"`.
- Duplicate `(file_name, sha256)` submissions raise `ValueError`.
- Non-primary documents cannot be labeled `VERIFIED_PRIMARY_EVIDENCE`.
- Distinct SHA-256 hashes linked to the same `transition_id` automatically flag both records `CONFLICTING_EVIDENCE`.

## Remaining Blocker
Primary official NSE corporate-action circulars / issuer filings for all `41` transition pairs still require legitimate acquisition (outside sandbox network) and human verification before any pair may be promoted to `VERIFIED_PRIMARY_EVIDENCE`.
