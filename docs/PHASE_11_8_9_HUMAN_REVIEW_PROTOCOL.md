# Phase 11.8.9 — Human Review Protocol

**Date:** `2026-12-28`

## Authorized Outcomes
- **`APPROVE`**: Only when primary official NSE Indices circular PDF and historical ISIN identity sufficiently support the exact event. Requires `evidence_inspected=true`, explicit rationale, authenticated JWT (`ADMIN`/`RESEARCHER`), and non-revoked/non-conflicted status.
- **`REJECT`**: Only when official evidence demonstrates the event is invalid or withdrawn. Requires explicit rationale.
- **`REQUEST_MORE_EVIDENCE`** (`NEEDS_MORE_EVIDENCE`): When primary documentation or page reference is incomplete.
- **`MARK_CONFLICTED`** (`CONFLICTED`): When two credible official sources disagree on symbol, ISIN, direction, or effective date.
- **`REQUEST_CORRECTION`**: Creates a non-destructive correction proposal linked via `supersedes_event_id`.

## Mandatory Audit Fields Per Decision
`event_id`, `isin`, `reviewer_user_id` (derived from JWT), `reviewer_role`, `decision`, `evidence_reference`, `reviewer_reason`, `timestamp` (UTC), `decision_version` (optimistic locking), and optional `request_id` (idempotency).

## Recommended Batch Order
1. **Priority 1 (`2` events):** `2024` `REVOCATION` events (`IREDA`, `VGUARD`).
2. **Priority 2 (`96` events):** `2025` events resolved from source manifest (`RESOLVED_FROM_SOURCE_MANIFEST`).
3. **Priority 3 (`1,027` events):** Remaining chronological batches (`2017` → `2026`).
