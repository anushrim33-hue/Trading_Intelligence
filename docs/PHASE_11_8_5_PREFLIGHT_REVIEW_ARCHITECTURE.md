# Phase 11.8.5 — Pre-Flight Review Architecture

**Date:** `2026-12-28`

## Reused Existing Components
- `backend/app/shared/security_master/evidence_ingestion.py`: Reused `_DISALLOWED_REVIEWERS` (`auto`, `system`, `model`, `self`, `script`, `bot`, `automated`), immutable evidence patterns, and append-only audit log design.
- `backend/app/shared/security_master/reconstruction.py` & `historical_universe.py`: Anchor-gated reconstruction remains strictly downstream of approved events.
- `backend/app/api/router.py`: Central FastAPI router; mounted new `membership_review.router` cleanly.

## New Minimal Extensions
- `backend/app/shared/security_master/human_review_queue.py`: `HumanReviewQueue`, `ReviewDecisionAction` (`APPROVE`, `REJECT`, `REQUEST_MORE_EVIDENCE`, `MARK_CONFLICTED`, `REQUEST_CORRECTION`), `HumanReviewPriority` (`HIGH`, `MEDIUM`, `NORMAL`), `HumanDecisionRecord`.
- `backend/app/api/routes/membership_review.py`: Read-only queue/stats/batches/detail endpoints backed by `PHASE_11_8_EVENT_REVIEW_STATUS.csv`.
