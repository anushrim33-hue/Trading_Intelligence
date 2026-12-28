# Phase 11.8 — Master Pre-Flight Audit

**Date:** `2026-12-28`

## Actual Verified Repository State
- **Phase 11.7:** `FULL PASS` (`2,474 / 2,474` official NSE bhavcopy ZIPs, `2,474 / 2,474` Nifty 500 TRI exact alignment, `10 / 10` official NSE CMTR holiday circular PDFs).
- **Anchor snapshots:** `8 / 8` `VERIFIED_ANCHOR` (`4,008 / 4,008` exact-date verified historical ISINs, weight sums `99.89%–100.05%`).
- **Historical membership events:** **`1,125`** (`562` `REMOVAL`, `561` `ADDITION`, `2` `REVOCATION`) — **`1,125 / 1,125 PENDING_REVIEW`**, `0` approved, `0` rejected, `0` conflicted.
- **Snapshot-vs-event discrepancies:** **`156 / 156`** classified (`0` unexplained).
- **ISIN transition candidates:** **`41`** pairs (`81` unique ISINs; `YESBANK` transitions twice).
- **Corporate-action primary archive:** **`1`** official PDF (`data/raw/nse/corporate_actions/CML60172_TATACOFFEE.pdf`, `468,415` bytes, SHA-256 `d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e`).
- **Alembic revisions:** `0001_baseline_phase10_3` → `0002_phase11_8_7_review` (non-destructive).
- **Prior test baseline:** `180 passed, 1 skipped, 0 failed` (`tests/test_phase10_3_postgres.py` skipped: `TEST_POSTGRES_URL` unset).
- **Prior verdicts preserved unchanged:** `11.8.4`, `11.8.5`, `11.8.6`, `11.8.7` = `CONDITIONAL_PASS`.
