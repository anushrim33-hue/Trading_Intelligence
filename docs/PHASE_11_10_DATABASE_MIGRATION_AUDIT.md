# PHASE 11.10 — DATABASE MIGRATION AUDIT (`0004`)

**Date:** `2026-12-28`

## Database Environment Identity
- **`DATABASE_URL` / `TEST_POSTGRES_URL`:** **Not set** in current environment (host PostgreSQL not targeted in this sandbox run).
- **Local Dev Workspace DB:** SQLite `data/workspace/tis_workspace.sqlite` (`323,584` bytes pre-change; `alembic_version` absent because dev SQLite uses `create_all`).
- **Pre-Change Backup:** `data/workspace/backups/tis_workspace_pre_phase11_10_part_a.sqlite` — **SHA-256 MATCH (`afdac3ff7b59b104...`)**.

## Migration `0004_phase11_10_ca_queue` Details
- **Revises:** `0003_phase11_8_13_ai_review`
- **Tables Created:** `ca_investigation_queue`, `evidence_acquisition_record`
- **Constraints & Indexes:**
  - `ca_investigation_queue`: PK `queue_id`, unique indexed `transition_id`, indexed `isin`, `resulting_isin`, `symbol_hint`, `priority_tier`, `status`.
  - `evidence_acquisition_record`: PK `record_id`, unique constraint `uq_evidence_file_sha256 (file_name, sha256)`, indexed `transition_id`, `isin`, `authority_tier`, `sha256`, `conflict_group_id`.
- **Upgrade & Reversible Downgrade Test (Isolated SQLite):** **`PASS`** (`test_alembic_0004_upgrade_and_reversible_downgrade` confirmed upgrade creates both tables and downgrade to `0003` drops ONLY those two tables, preserving `ai_evidence_recommendation`).
- **Local Dev SQLite Status:** Both tables created via `CAEvidenceRepository` and `41` `TIER_1_CRITICAL` pairs seeded idempotently.
- **Host PostgreSQL Status:** **PENDING** — run `alembic upgrade head` on host PostgreSQL once `DATABASE_URL` is configured (with a fresh `pg_dump` backup first).
