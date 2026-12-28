# Phase 11.8.5 — API and Database Audit

**Date:** `2026-12-28`

## Implemented FastAPI Endpoints (`backend/app/api/routes/membership_review.py`)
Mounted cleanly on `api_router` in `backend/app/api/router.py`:
- `GET /membership-review/stats` — aggregate review counts by status, year, type, and priority.
- `GET /membership-review/batches` — year-by-year review batch progress (`2017–2026`).
- `GET /membership-review/events` — filterable queue (`year`, `event_type`, `symbol`, `isin`, `review_status`, `priority`, `limit`).
- `GET /membership-review/events/{event_id}` — event detail + append-only review history.

## Database Note
- Existing Alembic schema and migrations preserved untouched. Persistent mutation endpoint intentionally deferred until live PostgreSQL reviewer-role auth wiring is approved (read-only API prevents any unauthenticated status change).
