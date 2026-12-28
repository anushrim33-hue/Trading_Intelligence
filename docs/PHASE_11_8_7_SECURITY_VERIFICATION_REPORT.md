# Phase 11.8.7 — Security Verification Report

**Date:** `2026-12-28`

- Reviewer identity (`user_id`, `role`) derived exclusively from server-verified JWT `TokenPayload`.
- Unauthenticated write requests return `401`; unauthorized roles (`READ_ONLY`, `PAPER_TRADER`) return `403`.
- Automated reviewer IDs (`auto`, `bot`, `system`, `script`, `model`, `self`, `automated`) blocked.
- `APPROVE` requires `evidence_inspected=True`, meaningful reason, verified ISIN, not revoked, not superseded, not conflicted, and not already approved.
