# PHASE 11.10 — ARCHITECTURE PLAN

**Phase:** `Phase 11.10 — Historical Data Evidence Resolution & Research Eligibility Completion`  
**Date:** `2026-12-28`  
**Mode:** **PLANNING & ARCHITECTURE DESIGN ONLY** (no production code modified, no migrations executed)

---

## 1. Existing Architecture Reused (No Duplication)
- **Raw Archives & Manifests:** `data/raw/nse/` (`2,474` bhavcopy ZIPs), `data/raw/nifty_indices/` (`10` TRI CSVs + `53+` reconstitution PDFs), `data/raw/nse/corporate_actions/CML60172_TATACOFFEE.pdf`.
- **Market Data Cache:** `data/warehouse/nse_daily_eq_cache.parquet` (`4,373,387` EQ rows, `3,758` symbols, `2016-12-30` → `2026-12-23`).
- **Security Master & Evidence:** `identity.py`, `historical_universe.py`, `corporate_actions.py`, `evidence_ingestion.py`, `human_review_queue.py`, `ai_evidence_reviewer.py`, `remediation_engine.py`, `eligibility.py`.
- **Price Adjustments:** `backend/app/shared/data/price_adjustments.py`.
- **Phase 11.9 Research Engine:** `backend/app/research/{fingerprints,feature_catalog,target_engine,walk_forward,dataset_engine}.py` (all 5 canonical SHA-256 fingerprint types preserved unchanged).
- **Database & Migrations:** Existing SQLAlchemy + Alembic `0001 → 0002 → 0003` (`membership_review_event_state`, `membership_review_decision`, `membership_review_audit_log`, `ai_evidence_recommendation`, `research_experiment`).
- **Frontend:** Dark TradingView terminal (`TerminalShell`, `TradingChart`, `TerminalWorkspacePage`, `ScreenerPage`), `MembershipReviewPage`, and `PredictiveResearchPage`.

## 2. Target Phase 11.10 Architecture Additions (Design Only)
1. **Human-in-the-Loop Membership Review Workbench** (extends `MembershipReviewPage` + existing JWT routes):
   - Four strictly separated panels: (1) Original PDF & Disk SHA-256 Check, (2) Structured Reconstitution Record, (3) AI Evidence Assistant (`RULE_BASED_BASELINE` or optional future LLM — strictly read-only, never writes to human decision tables), (4) Authenticated Human Decision Form (`APPROVE`, `REJECT`, `MARK_CONFLICTED`, `REQUEST_MORE_EVIDENCE`, `REQUEST_CORRECTION`).
   - Guided batch queues: `25`-event pilot first → `HIGH` priority (`13` events including both `REVOCATION`s) → remaining `1,087` events grouped by semi-annual review cycle (`2017–2026`).
2. **Primary Circular Acquisition Pipeline (41 `CRITICAL` ISIN Pairs)**:
   - Uses existing `register_acquired_document(...)` writing immutable bytes to `data/raw/nse/corporate_actions/` and append-only ledger `data/manifests/phase_11_8_15_evidence_acquisition_ledger.json`.
   - Every acquired document starts at `DOWNLOADED_PENDING_REVIEW`; promotion to `PRIMARY_CIRCULAR_VERIFIED` requires an explicit human sign-off record.
3. **Resumable Corporate-Action Investigation Worker (8,005 ISINs)**:
   - Checkpointable queue processed in prioritized tiers:
     - **Tier 1:** `41` `CRITICAL` ISIN transition pairs (`82` ISINs)
     - **Tier 2:** Active/historical Nifty 500 anchor ISINs (`~650–800` unique ISINs)
     - **Tier 3:** Liquid remaining EQ ISINs (`turnover` ranked)
     - **Tier 4:** Long-tail / illiquid / suspended ISINs
   - Persists per-ISIN state transitions (`NOT_YET_INVESTIGATED` → `IN_PROGRESS` → `NO_ACTION_IDENTIFIED_AFTER_REVIEW` | `ACTION_FOUND_PENDING_VERIFICATION` | `VERIFIED_ACTION` | `CONFLICTING_EVIDENCE` | `INSUFFICIENT_EVIDENCE`) with resumable cursor and rate-limit backoff.
4. **Minimal Database Strategy (Only If Needed)**:
   - Existing Alembic `0001–0003` already covers membership review and AI recommendations.
   - Proposed **optional** non-destructive migration `0004_phase11_10_ca_queue`: adds `ca_investigation_queue` (ISIN, tier, status, last_checked_at, evidence_doc_id, retry_count) and `evidence_acquisition_record` (SHA-256 unique constraint, authority tier, verification status, reviewer_user_id). Zero modifications to existing Phase 11.8/11.9 tables.
5. **API & Frontend Extensions (Design Only)**:
   - `GET /api/v1/remediation/ca-queue` (paginated, filterable by tier/status)
   - `POST /api/v1/remediation/ca-queue/{isin}/record-finding` (JWT `ADMIN`/`RESEARCHER`)
   - `GET /api/v1/remediation/transitions` (`41` pairs with primary circular status & links)
   - Dedicated **Evidence & CA Queue** view inside **Research Intelligence** alongside existing `Membership Review` and `Predictive Research`.
