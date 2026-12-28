# Phase 11.8.6 — Authenticated API Report

**Date:** `2026-12-28`  
**Module:** `backend/app/api/routes/membership_review.py`

## Endpoints
- `GET /membership-review/stats` — merged DB + 1,125-event ledger statistics.
- `GET /membership-review/batches` — year-by-year review batch progress.
- `GET /membership-review/events` — filterable review queue.
- `GET /membership-review/events/{event_id}` — event detail + persisted state, decision history, and audit log.
- `GET /membership-review/events/{event_id}/state` — current versioned review state.
- `GET /membership-review/events/{event_id}/history` — append-only decisions & audit entries.
- `POST /membership-review/events/{event_id}/decision` *(JWT required: `ADMIN` / `RESEARCHER`)* — records explicit decision deriving `reviewer_user_id` & `reviewer_role` strictly from `TokenPayload`.
- `POST /membership-review/events/{event_id}/correction` *(JWT required)* — creates non-destructive correction proposal linked via `supersedes_event_id`.
- `POST /membership-review/events/{event_id}/request-evidence` *(JWT required)* — requests additional primary evidence.
