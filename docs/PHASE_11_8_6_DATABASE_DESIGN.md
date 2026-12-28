# Phase 11.8.6 — Database Design

**Date:** `2026-12-28`  
**Module:** `backend/app/shared/db/membership_review_repo.py`

## Tables (Declarative SQLAlchemy 2.0)
1. **`membership_review_event_state`**: `event_id` (PK), `current_review_status`, `latest_decision_id`, `version` (optimistic locking), `updated_at`.
2. **`membership_review_decision`** *(append-only)*: `id` (PK), `event_id` (indexed), `decision`, `reviewer_user_id`, `reviewer_role`, `reviewer_reason`, `reviewer_comments`, `evidence_reference`, `correction_proposal_json`, `request_id` (unique idempotency key), `decision_version`, `created_at`.
3. **`membership_review_audit`** *(append-only)*: `id` (PK), `event_id` (indexed), `action`, `actor_user_id`, `actor_role`, `previous_status`, `new_status`, `reason`, `metadata_json`, `request_id` (indexed), `timestamp`.
