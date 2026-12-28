# Phase 11.8.11 — Controlled Pilot Human Review Protocol

**Date:** `2026-12-28`

## Decisions Available to Authorized Human Reviewers
1. **`APPROVE`** — Requires primary evidence inspection (`evidence_inspected=true`), explicit rationale, verified historical ISIN, and authenticated JWT (`ADMIN` / `RESEARCHER`).
2. **`REJECT`** — Requires explicit rationale explaining why the event is invalid or withdrawn.
3. **`CONFLICT / ESCALATE`** (`MARK_CONFLICTED` / `REQUEST_MORE_EVIDENCE` / `REQUEST_CORRECTION`) — Required whenever credible sources disagree or documentation is incomplete.

## Core Distinction (Never Conflated)
1. **Evidence exists** (file located in archive).
2. **Evidence is authentic & traceable** (valid 64-char SHA-256 hash matches manifest).
3. **Evidence supports the membership event** (table entry confirms exact symbol, direction, and effective date).
4. **Reviewer considers evidence sufficient** (explicit human judgment).

A matching SHA-256 hash alone is **never** proof that an event is historically correct.
