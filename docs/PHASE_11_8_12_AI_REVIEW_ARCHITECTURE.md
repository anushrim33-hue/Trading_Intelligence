# Phase 11.8.12 — AI Review Architecture

**Date:** `2026-12-28`

## Evaluator Honesty Statement
- **No external LLM is configured** in the current environment.
- The evaluator explicitly tags every output with **`evaluator_mode = "RULE_BASED_BASELINE"`** and `llm_configured = false`. It never pretends an AI/LLM model ran.

## Strictly Isolated Components
1. `backend/app/shared/security_master/ai_evidence_reviewer.py` — deterministic evaluator returning `AIEvidenceRecommendation` with `human_decision_altered = False`.
2. `backend/app/shared/db/ai_review_repo.py` — separate append-only table `ai_evidence_recommendation` (strictly isolated from `membership_review_decision` and `membership_review_audit`).
3. `backend/app/api/routes/ai_evidence_review.py` — mounted at `/ai-review` (`GET /summary`, `GET /events/{event_id}`, `POST /events/{event_id}/evaluate`).
