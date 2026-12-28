# Phase 11.8.6 — Security Audit

**Date:** `2026-12-28`

- Reviewer identity (`user_id`, `role`) is derived **strictly from server-verified JWT `TokenPayload`** — never trusted from request body.
- Unauthenticated write calls return `401`; unauthorized roles (`READ_ONLY`, `PAPER_TRADER`) return `403`.
- Automated reviewer names (`auto`, `bot`, `system`, `script`, `model`, `self`, `automated`) are rejected.
- `APPROVE` requires `evidence_inspected=True`, non-empty reason, verified ISIN, not revoked, not superseded, not conflicted, and not already approved.
- Duplicate `request_id` returns idempotent replay; stale `expected_version` returns `409 Conflict`.
- Transactions roll back atomically on error; no secrets or tokens logged.
