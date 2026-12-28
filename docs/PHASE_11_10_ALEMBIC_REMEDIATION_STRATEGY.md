# PHASE 11.10 — ALEMBIC REMEDIATION STRATEGY (READ-ONLY INVESTIGATION)

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** (zero migrations run, zero DB writes, zero code changes, zero backups altered)  
**Verdict:** **`CONDITIONAL PASS`** *(safe, reversible Option B adoption path identified; 3 minor legacy schema diffs documented below before any stamping is approved)*

---

## 1. Executive Summary
- Current dev SQLite (`data/workspace/tis_workspace.sqlite`) contains **all `24` application tables** expected at Alembic head `0004_phase11_10_ca_queue`, lacking only `alembic_version`.
- **`21 / 24` common tables are 100% schema-identical** to a fresh isolated DB migrated via `alembic upgrade head`.
- **`3` minor diffs** exist (all from legacy Phase 10.2 `ALTER TABLE` additions in `migrations.py`): missing `ix_paper_accounts_owner_id` + FK `paper_accounts.owner_id -> users.user_id`, missing `ix_paper_orders_client_order_id`, and `schema_migrations.version` width (`VARCHAR(32)` vs `VARCHAR(64)`).
- Both Phase 11.10 tables (`ca_investigation_queue`: **`41` rows**, `evidence_acquisition_record`: **`0` rows**) have **zero schema drift**.

---

## 2. Legacy-to-Alembic Migration Mapping

| Legacy (`schema_migrations` in `migrations.py`) | Alembic (`backend/alembic/versions/`) | Relationship |
| :--- | :--- | :--- |
| `0001_initial_phase10_2_schema` | `0001_baseline_phase10_3` | Equivalent (`Base.metadata.create_all(checkfirst=True)` + Phase 10.2 column guards). |
| `0002_ownership_and_idempotency_columns` | Included inside `0001_baseline_phase10_3` | Equivalent columns added via `ALTER TABLE`, **but** legacy `ALTER TABLE` omitted 2 indexes and 1 SQLite FK. |
| *(Created via `create_all`)* | `0002_phase11_8_7_review` | Equivalent (`_ReviewBase.metadata.create_all`). |
| *(Created via `create_all`)* | `0003_phase11_8_13_ai_review` | Equivalent (`_AIReviewBase.metadata.create_all`). |
| *(Created via `create_all`)* | `0004_phase11_10_ca_queue` | Equivalent (`_CAEvidenceBase.metadata.create_all`). |

**Note on `backend/alembic/env.py`:** `target_metadata` registers only `Base.metadata` (`paper_models`). Revisions `0002`, `0003`, and `0004` intentionally use isolated declarative bases (`_ReviewBase`, `_AIReviewBase`, `_CAEvidenceBase`) with `create_all(checkfirst=True)`. Future `alembic revision --autogenerate` runs will not see those 5 tables unless their metadata is combined.

---

## 3. Full Schema Reconciliation (`dev SQLite` vs Fresh `Alembic Head`)

- **Only in dev SQLite:** None (`[]`).
- **Only in Alembic head:** `['alembic_version']`.
- **Common tables identical (`21 / 24`):** All tables **except** the 3 below, including `ca_investigation_queue` (`41` rows), `evidence_acquisition_record` (`0` rows), `ai_evidence_recommendation`, `membership_review_event_state`, `membership_review_decision`, and `membership_review_audit`.
- **Exact 3 diffs:**
  1. `paper_accounts`: missing index `ix_paper_accounts_owner_id`, missing FK `owner_id -> users.user_id` (column position differs due to legacy `ALTER TABLE`).
  2. `paper_orders`: missing index `ix_paper_orders_client_order_id` (column position differs due to legacy `ALTER TABLE`).
  3. `schema_migrations`: `version` is `VARCHAR(32)` nullable PK (ORM: `VARCHAR(64)` NOT NULL PK); `applied_at` is `TIMESTAMP` (ORM: `DATETIME`).

---

## 4. Three-Option Strategy Comparison

| Criterion | Option A: Keep Legacy on Dev SQLite | **Option B: Verified Stamp to `0004` (+ 2 Additive Indexes)** | Option C: One-Time Bridge Migration |
| :--- | :--- | :--- | :--- |
| **Safety** | High | **High (verified backup + zero table rebuilds)** | Medium (complex dual-table state logic) |
| **Data-loss risk** | None | **None** | Low-Medium |
| **Migration consistency** | Poor (permanent split) | **High (single Alembic source of truth)** | Medium (dead bridge code retained forever) |
| **Future maintainability** | Poor | **High** | Medium |
| **Rollback complexity** | Low | **Low (file restore from SHA-256 backup)** | High |
| **SQLite & PostgreSQL compat.** | Poor | **High** | Medium |

### Recommendation: **Option B (Explicitly Approved Later — NOT Executed Yet)**
1. Stamp `data/workspace/tis_workspace.sqlite` to `0004_phase11_10_ca_queue` after creating the two missing non-destructive indexes (`CREATE INDEX IF NOT EXISTS ix_paper_accounts_owner_id`, `CREATE INDEX IF NOT EXISTS ix_paper_orders_client_order_id`).
2. Leave `schema_migrations` intact as historical read-only provenance (do not drop it).
3. Defer rebuilding `paper_accounts` solely for the SQLite FK until a clean database cutover is needed (FK is already enforced on fresh DBs and PostgreSQL).

---

## 5. Backup, Rollback & Recovery Plan
1. Stop FastAPI server briefly (avoid active SQLite write locks).
2. Create timestamped backup under `data/workspace/backups/` and verify exact byte SHA-256 match against source.
3. Run `PRAGMA integrity_check;` on both source and backup.
4. Capture row counts across all `24` tables (explicitly confirming `ca_investigation_queue = 41`).
5. **Rollback / Halfway Failure:** Stop backend, restore backup copy over `tis_workspace.sqlite`, verify SHA-256 matches pre-migration hash, re-check row counts.

---

## 6. PostgreSQL Readiness Notes (No Connection Attempted)
- **JSON vs JSONB:** Existing tables use standard SQLAlchemy `Text`/JSON serialization — compatible with PostgreSQL.
- **Foreign Keys:** Enforced natively in PostgreSQL (`0001` creates `paper_accounts.owner_id -> users.user_id` properly on fresh DBs).
- **Indexes & Uniqueness:** `uq_evidence_file_sha256 (file_name, sha256)` and all explicit indexes are standard SQL compatible with PostgreSQL 16.
- **Required Env:** `DATABASE_URL` (and `TEST_POSTGRES_URL` for disposable tests), plus verified `pg_dump` backup prior to running `alembic upgrade head`.

---

## 7. Unresolved Questions for Explicit Approval
1. Approve **Option B** (add the 2 missing indexes + stamp dev SQLite to `0004_phase11_10_ca_queue`, leaving `schema_migrations` intact)?
2. Should `env.py` combine `_ReviewBase`, `_AIReviewBase`, and `_CAEvidenceBase` metadata in a future maintenance task?
3. When will `DATABASE_URL` be configured on host PostgreSQL to execute `alembic upgrade head` (post `pg_dump`)?

---

## 8. Files Inspected (Read-Only)
- `backend/alembic/env.py`
- `backend/alembic/versions/0001_baseline_phase10_3.py`
- `backend/alembic/versions/0002_phase11_8_7_membership_review.py`
- `backend/alembic/versions/0003_phase11_8_13_ai_review_table.py`
- `backend/alembic/versions/0004_phase11_10_ca_evidence_queue.py`
- `backend/app/shared/db/migrations.py`
- `data/workspace/tis_workspace.sqlite` *(read-only URI `?mode=ro`)*
- Temp isolated SQLite DB created strictly inside `tempfile.TemporaryDirectory()` *(deleted automatically)*
