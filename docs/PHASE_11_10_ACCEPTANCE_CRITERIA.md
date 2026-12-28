# PHASE 11.10 — ACCEPTANCE CRITERIA

**Date:** `2026-12-28`  
**Mode:** **PLANNING ONLY**

## Measurable Acceptance Criteria

| # | Criterion | Verification Method | Target Threshold |
| :--- | :--- | :--- | :--- |
| 1 | Existing Phase 11.9 functionality preserved | Full `pytest` + `npm run build` + browser check | `0` regressions |
| 2 | Human membership review authenticity | DB audit of `membership_review_decision` | `100%` JWT-authenticated human decisions; `0` AI/automated approvals |
| 3 | Pilot review completed | `PHASE_11_8_11` status check | `25 / 25` reviewed with evidence references |
| 4 | 41 `CRITICAL` ISIN transition pairs resolved or formally unresolved | `phase_11_8_16` / CA ledger audit | `41 / 41` have either `PRIMARY_CIRCULAR_VERIFIED` or documented failed-search `INSUFFICIENT_EVIDENCE` (quarantined) |
| 5 | Tier 2 (Nifty 500 ISINs) CA coverage | `ca_investigation_queue` query | `100%` transitioned out of `NOT_YET_INVESTIGATED` |
| 6 | Evidence SHA-256 integrity | Disk byte hash audit | `100%` of archived PDFs match recorded SHA-256 |
| 7 | Separate research eligibility gates enforced | Automated eligibility tests | `BLOCKED` returned whenever mandatory gates are unmet |
| 8 | Materialized dataset fingerprints distinct from spec fingerprints | `fingerprints.py` tests | Distinct content hash emitted when dataset Parquet is written |
| 9 | Database migration safety | Alembic upgrade/downgrade + host PostgreSQL check | Clean idempotent upgrade, `0` data loss |
| 10 | Track B intraday honesty | API + UI check | Remains `BLOCKED` unless genuine licensed 1m/5m bars exist |
| 11 | No predictive models trained / no live trading | Repository & config audit | `0` trained models, `live_trading_enabled == False` |
