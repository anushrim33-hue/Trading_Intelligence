# Phase 11.8.5 — Human Review Workflow

**Date:** `2026-12-28`  
**Module:** `backend/app/shared/security_master/human_review_queue.py`

## Enforced Controls
- **5 explicit decisions:** `APPROVE`, `REJECT`, `REQUEST_MORE_EVIDENCE`, `MARK_CONFLICTED`, `REQUEST_CORRECTION`.
- **Authorized roles:** `reviewer`, `admin`, `lead_researcher`, `governance_officer`.
- **Blocked automated reviewers:** `""`, `auto`, `system`, `model`, `self`, `script`, `bot`, `automated`.
- **Mandatory reason** for every decision.
- **Blocked approvals:** duplicate approval of already-`APPROVED` events, approval of `REVOKED` events, approval of `CONFLICTED` events, approval without verified ISIN.
- **Immutable original events & append-only `HumanDecisionRecord` history.**
- **Correction proposals** preserve the original record via `supersedes_event_id`.
