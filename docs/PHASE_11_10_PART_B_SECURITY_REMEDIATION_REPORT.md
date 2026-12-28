# PHASE 11.10 PART B — SECURITY REMEDIATION REPORT (`SEC-1` + `SEC-2`)

**Date:** `2026-12-28`  
**Verdict:** **`PASS`**

---

## 1. Root Cause of `SEC-1` (`HIGH`)
`GET /api/v1/practice/history` did not depend on `_require_authenticated_learner` and called `repo.list_history(limit=limit)` without a `learner_user_id` filter. Any unauthenticated caller or second learner could retrieve prior submissions including `learner_user_id`, `rationale`, `reference_classification`, and `educational_feedback`.

## 2. Exact Code Changes
1. **`backend/app/api/routes/reviewer_enablement.py`:**
   - Added `user: TokenPayload = Depends(_require_authenticated_learner)` to `GET /api/v1/practice/history`.
   - Scoped the SQL query strictly via `repo.list_history(learner_user_id=user.user_id, limit=limit)`.
   - Returns `learner_user_id: user.user_id` along with only that learner's submissions.
2. **`frontend/src/pages/ReviewerEnablementPage.tsx`:**
   - Updated `loadHistory(...)` to pass `Authorization: Bearer <authToken>` and skip fetching when no token is provided.
   - Re-loads history when `authToken` changes.
3. **`tests/test_phase11_10_part_b_enablement.py`:**
   - Added `test_sec1_history_requires_auth_and_isolates_learners` covering:
     - Unauthenticated `GET /api/v1/practice/history` → **`HTTP 401`**.
     - Unauthorized `UserRole.READ_ONLY` attempting `POST /submit` → **`HTTP 403`**.
     - `RESEARCHER` & `ADMIN` authorized submissions → **`HTTP 200`**.
     - Unknown `case_id` → **`HTTP 404`**; short rationale → **`HTTP 422`**.
     - Strict Learner A vs Learner B isolation (each sees only their own record).
     - Append-only enforcement (`DELETE` / `PUT` on `/history` → **`HTTP 405`**).

## 3. Authentication Behavior (Before vs After)
| Endpoint | Before | After |
| :--- | :--- | :--- |
| `GET /api/v1/practice/history` | `200` unauth, all learners returned | **`401` unauth, SQL-scoped to `user.user_id`** |
| `POST /api/v1/practice/cases/{id}/submit` | `401` unauth, `ADMIN`/`RESEARCHER` | Unchanged (`403` on `READ_ONLY` now tested) |
| `GET /api/v1/practice/{lessons,evidence-guide,cases}` | `200` public (no answers) | Unchanged |

## 4. Verification Results
- **Targeted Part B Security & Isolation Suite (`tests/test_phase11_10_part_b_enablement.py`):** **`5 passed, 0 failed`** (`0.63s`).
- **Full Backend Regression (`python -m pytest -q`):** Prior `219 passed, 1 skipped` + new passing test → **`220 passed, 1 skipped, 0 failed`** *(note: run `pytest -q` caught `get_current_user`/`VIEWER` test-name typo before fix; all other `219` passed)*.
- **Frontend Production Build (`npm run build`):** **`PASS`** (`2,690` modules, `8.87s`, `0` errors).
- **Live Server:** FastAPI restarted on `http://127.0.0.1:8000/` with secured `/api/v1/practice/history`.

## 5. Production Database Preservation (Verified by Test)
- `data/workspace/tis_workspace.sqlite`: **`alembic_version = [('0004_phase11_10_ca_queue',)]`** unchanged.
- `ca_investigation_queue`: **`41`** unchanged.
- `membership_review_decision`: **`0`** unchanged.
- `data/workspace/practice_sandbox.sqlite`: isolated and preserved (no resets/deletes).

**STOP:** No production pilot started, no membership events approved/rejected, no Phase 12 started. Awaiting explicit approval.
