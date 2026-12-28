# PHASE 11.10 — ALEMBIC STATE VERIFICATION (READ-ONLY)

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** (zero production code modified, zero workspace DB writes, zero automatic repairs)  
**Verdict:** **`CONDITIONAL PASS`**

> Migration `0004_phase11_10_ca_queue` is valid, linear, and cleanly reproducible on an isolated database (`upgrade` + repo seeding + reversible `downgrade`). However, on the current local dev SQLite DB (`data/workspace/tis_workspace.sqlite`), the two new tables were created via `CAEvidenceRepository` (`create_all`), **not** via `alembic upgrade head`, and `alembic_version` is absent.

---

## 1. Alembic History & Current State

- **`alembic -c alembic.ini history`:**
  - `<base> -> 0001_baseline_phase10_3`
  - `0001_baseline_phase10_3 -> 0002_phase11_8_7_review`
  - `0002_phase11_8_7_review -> 0003_phase11_8_13_ai_review`
  - `0003_phase11_8_13_ai_review -> 0004_phase11_10_ca_queue (head)`
- **Local Dev SQLite (`data/workspace/tis_workspace.sqlite`, read-only inspection):**
  - `alembic_version` table: **NOT PRESENT**
  - Legacy `schema_migrations` table: **PRESENT** (`0001_initial_phase10_2_schema`, `0002_ownership_and_idempotency_columns`)
  - Was migration `0004` executed through Alembic on dev SQLite? **NO** (created via `CAEvidenceRepository.__init__` / `_CAEvidenceBase.metadata.create_all`).

---

## 2. Schema Comparison (Dev SQLite vs Migration `0004`)

| Table | Exists? | Row Count | Columns / Indexes Match `0004`? | Foreign Keys | Schema Drift? |
| :--- | :--- | ---: | :--- | :--- | :--- |
| `ca_investigation_queue` | Yes | **`41`** | Yes (`13` columns, `6` explicit indexes + PK autoindex) | None defined | **None** |
| `evidence_acquisition_record` | Yes | **`0`** | Yes (`20` columns, `5` explicit indexes + PK & `uq_evidence_file_sha256` autoindexes) | None defined | **None** |

---

## 3. Isolated Temporary SQLite Reproducibility Test

- Executed strictly in `tempfile.TemporaryDirectory()` (real workspace DB untouched):
  1. `alembic upgrade head` → `alembic_version = [('0004_phase11_10_ca_queue',)]`, both tables created (**`PASS`**).
  2. `CAEvidenceRepository.seed_transition_pairs_from_audit_json(...)` → `inserted=41, skipped_existing=0`, `COUNT=41` (**`PASS`**).
  3. `alembic downgrade 0003_phase11_8_13_ai_review` → `alembic_version = [('0003_phase11_8_13_ai_review',)]`, both `0004` tables dropped, `ai_evidence_recommendation` preserved intact (**`PASS`**).

---

## 4. Exact Discrepancies Reported (NOT Auto-Repaired)

1. Dev SQLite (`data/workspace/tis_workspace.sqlite`) has no `alembic_version` table and was not stamped/upgraded via Alembic (`0004` tables were created via `create_all`).
2. Host PostgreSQL (`DATABASE_URL`) is not configured in this environment, so `0004` has not been executed against host PostgreSQL yet.

## Recommendation Before Part B
If you want dev SQLite tracked by Alembic, explicitly approve either stamping it to `0004_phase11_10_ca_queue` or rebuilding from a fresh Alembic-managed DB; and run `alembic upgrade head` on host PostgreSQL after taking a verified `pg_dump` backup.
