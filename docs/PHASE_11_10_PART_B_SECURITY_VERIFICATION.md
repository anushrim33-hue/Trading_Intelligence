# PHASE 11.10 PART B — INDEPENDENT SECURITY VERIFICATION (READ-ONLY)

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** (zero code changes, zero DB writes, zero test edits, zero repairs)  
**Final Verdict:** **`CONDITIONAL PASS`** *(database isolation and `/submit` JWT auth pass cleanly, but `GET /api/v1/practice/history` lacks authentication/per-user scoping and leaks `reference_classification` from prior submissions)*

---

## 1. Endpoint-by-Endpoint Authentication Matrix (`enforce_user_auth=True`)

| Endpoint | Method | Auth Required? | Role Check? | Unauth HTTP | Leaks Reference Answers? | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `/api/v1/practice/lessons` | `GET` | No | None | `200` | No | Public static beginner lessons. |
| `/api/v1/practice/evidence-guide` | `GET` | No | None | `200` | No | Public static reference table. |
| `/api/v1/practice/cases` | `GET` | No | None | `200` | **No** | Exact keys: `case_id, description, evidence_packet, label, questions, title`. |
| `/api/v1/practice/cases/{case_id}/submit` | `POST` | **Yes (JWT)** | `ADMIN`, `RESEARCHER` | **`401`** | Post-submit only (expected) | Uses `_require_authenticated_learner` (`require_roles`). |
| `/api/v1/practice/history` | `GET` | **No (ISSUE)** | **None (ISSUE)** | **`200`** | **Yes (indirect via prior submissions)** | Returns `learner_user_id`, `rationale`, `reference_classification`, and `educational_feedback` for all learners. |

---

## 2. Database Isolation Findings (`PASS`)
- **Practice DB:** `data/workspace/practice_sandbox.sqlite` (exists, single table `practice_review_submission`, `0` foreign keys).
- **ORM Isolation:** Dedicated `_PracticeBase` in `backend/app/shared/security_master/reviewer_enablement.py`; separate SQLAlchemy `engine` and `sessionmaker`.
- **Production DB Untouched:** Never imports or shares sessions with `tis_workspace.sqlite`; `membership_review_*`, `ai_evidence_recommendation`, `ca_investigation_queue`, and `evidence_acquisition_record` cannot be mutated by practice code.
- **ID Separation:** Practice submission IDs use `PRAC_<hex>`.
- **Append-Only:** `PracticeRepository` exposes only `add()` (no update/delete methods).

---

## 3. Reference Answer Leakage Findings
- `GET /api/v1/practice/cases`: **PASS** — strips both `reference_classification` and `explanation`.
- `ReviewerEnablementPage.tsx`: **PASS** — does not preload or store reference answers before submission.
- `GET /api/v1/practice/history`: **`HIGH` — Indirect Leakage & Missing Auth.** An unauthenticated caller (or another learner) can read all prior practice submissions, including `reference_classification` and `educational_feedback`!

---

## 4. Existing Test Coverage & Missing Security Tests

### Covered in `tests/test_phase11_10_part_b_enablement.py`
- Public `cases` strips `reference_classification` and `explanation`.
- Separate `practice_sandbox.sqlite` path.
- Rationale (`>=10` chars) and evidence reference (`>=1`) validation.
- Match vs mismatch educational feedback and append-only history.
- Unauthenticated `POST /submit` returns `401` (`enforce_user_auth=True`).
- Production DB (`0004_phase11_10_ca_queue`, `ca_investigation_queue=41`, `membership_review_decision=0`) unchanged.

### Missing Security Tests (`MEDIUM`)
1. `GET /api/v1/practice/history` returning `401` when unauthenticated and scoping records to the authenticated `user.user_id` (unless `ADMIN`).
2. `POST /api/v1/practice/cases/{case_id}/submit` returning `403` for unauthorized roles (e.g., `VIEWER`).
3. Explicit test verifying `POST /submit` rejects unknown `case_id` with `404`.
4. Explicit test verifying `GET /practice/cases` ignores query parameters attempting to reveal answers.

---

## 5. Issues Classified by Severity

| ID | Severity | Issue | Recommended Remediation (NOT Applied) |
| :--- | :--- | :--- | :--- |
| **SEC-1** | **`HIGH`** | `GET /api/v1/practice/history` is unauthenticated and returns all learners' submissions including `reference_classification` & `educational_feedback`. | Require JWT via `_require_authenticated_learner` and scope results to `user.user_id` (allow all only for `UserRole.ADMIN`). |
| **SEC-2** | **`MEDIUM`** | Missing automated test for `403` unauthorized role on `/submit` and auth/scoping tests on `/history`. | Add explicit `401`/`403`/per-user scoping tests in `test_phase11_10_part_b_enablement.py`. |
| **SEC-3** | **`LOW`** | `GET /practice/{lessons,evidence-guide,cases}` are unauthenticated. | Acceptable for non-sensitive educational content; document as intentionally public or gate behind JWT if desired. |

**STOP:** Read-only audit complete. No issues were repaired. Awaiting explicit approval before fixing `SEC-1`/`SEC-2` or starting the production pilot.
