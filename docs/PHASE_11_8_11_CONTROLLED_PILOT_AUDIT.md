# Phase 11.8.11 — Controlled Pilot Audit

**Date:** `2026-12-28`  
**Pilot Manifest:** [`PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv`](PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv)

## Deterministic Selection Breakdown (`25` Events)
- **By type:** `2` `REVOCATION` (`IREDA`, `VGUARD`), `10` `ADDITION`, `13` `REMOVAL`.
- **By year:** `2017–2023` & `2026`: `2` each (`1` ADD + `1` REM); `2024`: `4` (`2` REV + `1` ADD + `1` REM); `2025`: `5` (`1` ADD + `1` REM + `3` `RESOLVED_FROM_SOURCE_MANIFEST` audit cases).
- **SHA-256 valid:** **`25 / 25` (`100.00%`)**.
- **Actual human decisions completed:** **`0 / 25`** *(multiple genuine human reviewers unavailable in automated execution; agreement statistics intentionally NOT manufactured)*.
- **Non-pilot events preserved:** **`1,100 / 1,100 PENDING_REVIEW`** (total ledger **`1,125 / 1,125 PENDING_REVIEW`**).

## Clear Separation
- **Automated validation:** `PASS` (manifest integrity, uniqueness, SHA-256 format, year/type coverage).
- **PostgreSQL infrastructure:** `PASS` (verified live in Phase 11.8.8: `9/9` checks + `2/2` pytest).
- **Actual human review:** **`PENDING` (`0 / 25` decided)**.
- **Reviewer agreement:** **`NOT_MEASURED` (no genuine human reviewers executed pilot yet)**.
