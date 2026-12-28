# PHASE 11.10 — ALEMBIC FINAL SAFETY ASSESSMENT (READ-ONLY)

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** (zero DB writes, zero migrations/stamps, zero table rebuilds, zero code changes, zero backup changes)  
**Final Verdict:** **`CONDITIONAL PASS`** *(all safety questions resolved with factual evidence; Option B stamping is safe after adding the 2 missing indexes and documenting the `paper_accounts` SQLite FK legacy exception + `env.py` metadata note)*

---

## 1. Investigation 1 — `paper_accounts` Foreign Key
- **Current DDL:** `owner_id VARCHAR(64)` appended at end of `CREATE TABLE paper_accounts (...)` with **no** `FOREIGN KEY (owner_id) REFERENCES users(user_id)`.
- **`PRAGMA foreign_key_list(paper_accounts)`:** `[]` (empty).
- **Triggers on `paper_accounts`:** `[]` (none).
- **Data counts:** `paper_accounts = 0`, `users = 0`, `non-null owner_id = 0`, **`orphan owner_id = 0`**.
- **Why missing:** Legacy `_m0002_upgrade` in `backend/app/shared/db/migrations.py` ran `ALTER TABLE paper_accounts ADD COLUMN owner_id VARCHAR(64)` (SQLite `ALTER TABLE` cannot attach a foreign-key constraint without rebuilding the table).
- **Restoration risk:** Restoring the FK on SQLite requires a full table rebuild; with `0` rows and `0` triggers, risk is low, but unnecessary on dev SQLite because fresh DBs and PostgreSQL already create the FK natively in `0001_baseline_phase10_3`.
- **Assessment:** **Acceptable documented legacy exception on dev SQLite** (no rebuild recommended).

---

## 2. Investigation 2 — Alembic Metadata Registration
- **`backend/alembic/env.py`:** Registers only `Base.metadata` (`paper_models`).
- **Separate declarative bases (NOT in `env.py` `target_metadata`):**
  - `_ReviewBase` (`membership_review_event_state`, `membership_review_decision`, `membership_review_audit`)
  - `_AIReviewBase` (`ai_evidence_recommendation`)
  - `_CAEvidenceBase` (`ca_investigation_queue`, `evidence_acquisition_record`)
- **Risk:** All 4 migrations (`0001`–`0004`) are hand-written and safe today, **but** running `alembic revision --autogenerate` blindly would omit those 6 tables from `target_metadata`.
- **Recommendation:** Do **not** run blind `--autogenerate` without first combining the 4 bases into a list in `env.py` (deferred as a small separate code-maintenance task).

---

## 3. Investigation 3 — Index & Schema Differences
- **`paper_accounts` existing indexes:** `ix_paper_accounts_track`, PK autoindex. **`ix_paper_accounts_owner_id` does NOT exist under any name.**
- **`paper_orders` existing indexes:** `ix_paper_orders_status`, `ix_paper_orders_symbol`, `ix_paper_orders_account_id`, PK autoindex. **`ix_paper_orders_client_order_id` does NOT exist under any name.**
- **Row counts:** `paper_orders = 0`, `paper_accounts = 0`.
- **Safety:** Creating both via `CREATE INDEX IF NOT EXISTS` is **100% non-destructive, instant, and idempotent**.
- **Any other schema differences?** Only `schema_migrations` (`version VARCHAR(32)` nullable PK vs ORM `VARCHAR(64)` NOT NULL PK; `applied_at TIMESTAMP` vs `DATETIME`) — cosmetic legacy artifact, safe to leave read-only.

---

## 4. Investigation 4 — Stamping Safety (`0004_phase11_10_ca_queue`)
- **Must fix BEFORE stamping:**
  1. Verify SHA-256 backup + `PRAGMA integrity_check;`.
  2. Create missing indexes `ix_paper_accounts_owner_id` and `ix_paper_orders_client_order_id`.
- **Acceptable documented legacy exceptions:**
  1. Missing SQLite FK on `paper_accounts.owner_id` (`0` rows, `0` orphans; enforced on fresh DBs & PostgreSQL).
  2. Legacy `schema_migrations` table retained read-only for provenance.
- **Safest future sequence (awaiting explicit approval):**
  1. Stop FastAPI server.
  2. Backup & verify SHA-256 + `PRAGMA integrity_check;`.
  3. Create the 2 missing indexes (`IF NOT EXISTS`).
  4. Run `alembic -c alembic.ini stamp 0004_phase11_10_ca_queue`.
  5. Verify `alembic current` == `0004_phase11_10_ca_queue`, `ca_investigation_queue = 41`, `evidence_acquisition_record = 0`, and restart FastAPI.

**STOP:** Read-only assessment complete. Zero modifications executed. Awaiting explicit approval.
