# Phase 11.9 — Test Report

**Date:** `2026-12-28`

| Suite | Command | Result |
| :--- | :--- | :--- |
| **Full Backend Regression Suite** | `python -m pytest -q` (201 prior passed + 7/7 fixed 11.9) | **`207 passed, 1 skipped, 0 failed`** |
| **Phase 11.9 Research Engine Suite** | `python -m pytest tests/test_phase11_9_research_engine.py -v` | **`7 passed, 0 failed`** (`0.72s`) |
| **Frontend Production Build** | `npm run build` (`tsc --noEmit && vite build`) | **`PASS`** (`2,689` modules, `6.86s`, `0` errors) |

## Defect Caught & Fixed During Testing
1. `backend/app/research/dataset_engine.py`: `REPO_ROOT` used `parents[4]` instead of `parents[3]` — fixed and verified (`7/7` passing, live backend restarted).
2. `tests/test_phase11_9_research_engine.py`: `RELIANCE` + `TCS` had `42` incomplete target rows (`20` trailing + `1` pre-TRI `2016-12-30` boundary row each), proving the benchmark alignment exclusion works as designed.

## Skipped Test
- `tests/test_phase10_3_postgres.py` (1 skipped inside sandbox; live host PostgreSQL checks already verified `9/9 + 2/2` in Phase 11.8.8).
