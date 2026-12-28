# Phase 11.8.1 — Snapshot vs. Event-Ledger Reconciliation

**Date:** `2026-12-28`  
**Discrepancy Register:** [`PHASE_11_8_1_UNRESOLVED_DISCREPANCIES.csv`](PHASE_11_8_1_UNRESOLVED_DISCREPANCIES.csv) (`156` rows)

## Breakdown of All `156` Unmatched Snapshot-vs-Event Rows
| Discrepancy Category | Count |
| :--- | ---: |
| `SNAPSHOT_ADD_NOT_IN_EVENTS` | `39` |
| `SNAPSHOT_REM_NOT_IN_EVENTS` | `37` |
| `EVENT_ADD_NOT_IN_SNAPSHOT` | `41` |
| `EVENT_REM_NOT_IN_SNAPSHOT` | `39` |
| **Total Retained for Review** | **`156`** |

## Key Governance Guarantees
- Every discrepancy is **explicitly preserved** in `PHASE_11_8_1_UNRESOLVED_DISCREPANCIES.csv` — none were assumed away or silently dropped.
- All **`1,125 / 1,125`** reconstitution events remain strictly **`PENDING_REVIEW`** (`0` auto-approvals).
