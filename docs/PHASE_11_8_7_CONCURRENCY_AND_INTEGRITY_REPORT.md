# Phase 11.8.7 — Concurrency and Integrity Report

**Date:** `2026-12-28`

- Optimistic concurrency (`expected_version` check returning HTTP `409 Conflict` on mismatch) verified in `test_phase11_8_6_persistent_review.py`.
- Unique `request_id` idempotent replay verified in `test_phase11_8_6_persistent_review.py`.
- Append-only `membership_review_decision` and `membership_review_audit` rows preserved across Alembic downgrade (`test_phase11_8_7_alembic_and_e2e.py`).
- Multi-session live PostgreSQL concurrency test remains pending until Docker PostgreSQL is reachable.
