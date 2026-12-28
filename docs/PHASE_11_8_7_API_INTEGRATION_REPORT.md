# Phase 11.8.7 — API Integration Report

**Date:** `2026-12-28`

All 9 routes mounted on `api_router` under `/membership-review`:
- `GET /stats`, `GET /batches`, `GET /events`, `GET /events/{event_id}`, `GET /events/{event_id}/state`, `GET /events/{event_id}/history`
- `POST /events/{event_id}/decision`, `POST /events/{event_id}/correction`, `POST /events/{event_id}/request-evidence` (server-side JWT `ADMIN`/`RESEARCHER` required; reviewer identity derived strictly from `TokenPayload`).
