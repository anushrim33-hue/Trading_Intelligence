# Phase 11.8.7 — Statistics Reconciliation Report

**Date:** `2026-12-28`

- Total historical ledger events: **`1,125`** (`562` `REMOVAL`, `561` `ADDITION`, `2` `REVOCATION`).
- Persisted human review states: **`0`**.
- Actual counts: **`PENDING_REVIEW: 1,125` | `APPROVED: 0` | `REJECTED: 0` | `CONFLICTED: 0`**.
- Zero hardcoded dashboard counts; live `get_merged_stats` strictly distinguishes missing state rows (`PENDING_REVIEW`) from reviewed decisions.
