# Phase 11.8.15 — Test Report

**Date:** `2026-12-28`

| Verification Suite | Command | Result |
| :--- | :--- | :--- |
| **Full Backend Regression + Phase 11.8.15** | `python -m pytest -q` | **`194 passed, 1 skipped, 0 failed`** (`20.15s`, `54` pre-existing warnings) |
| **Phase 11.8.15 Remediation Suite** | `tests/test_phase11_8_15_remediation.py` | **`5 passed, 0 failed`** |
| **Terminal Market API Suite** | `backend/tests/test_terminal_market_api.py` | **`6 passed, 0 failed`** *(verified prior to 11.8.15 docs; untouched)* |
| **Alembic Migrations (`0001 → 0002 → 0003`)** | Included in `pytest -q` (`test_phase10_3_alembic.py`, `test_phase11_8_7_alembic_and_e2e.py`, `test_phase11_8_13_ai_migration.py`) | **`PASS`** |
| **Frontend Production Build** | `npm run build` (`tsc --noEmit && vite build`) | **`PASS`** (`2,688` modules, `6.90s`, `0` TypeScript errors) |

## Skipped Test
- `tests/test_phase10_3_postgres.py` (1 skipped inside sandbox; live host PostgreSQL checks already verified `9/9` + `2/2` in Phase 11.8.8).

## Key Assertions Verified
- `auto_approvals_performed == 0`
- `1,125 / 1,125` events remain `PENDING_HUMAN_REVIEW`
- `1,125 / 1,125` events resolve to actual PDFs on disk by exact SHA-256 (`714` exact filename + `411` SHA-256 content match, **`0` missing on disk**)
- `41 / 41` ISIN transition pairs prioritized `CRITICAL` (`0` falsely resolved)
- `8,087` corporate-action coverage ISINs accurately counted (`8,005` `NOT_YET_INVESTIGATED`, `81` transition-pending, `1` `OFFICIAL_NOTICE_FOUND_PENDING_REVIEW`)
- `register_acquired_document()` enforces `DOWNLOADED_PENDING_REVIEW` and rejects duplicate `(file_name, sha256)`
- `/api/v1/remediation/inventory` and `/api/v1/remediation/events/{event_id}/evidence-check` return valid payloads and `404` for unknown IDs
