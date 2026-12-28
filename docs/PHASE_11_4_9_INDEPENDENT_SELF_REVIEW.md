# Phase 11.4.9 — Independent Self-Review

**Date:** `2026-12-28` | **Verdict:** **`PASS`** *(for 2017 acquisition; `TATACOFFEE` carried-over `MEDIUM` defect preserved open)*

| # | Check | Classification | Evidence |
| :---: | :--- | :--- | :--- |
| 1 | Complete 2017 Nifty Indices press-release archive searched (`57` DOM rows) | **PASS** | `11` archived (`2` semi-annual + `8` ad-hoc/rescheduled + `1` guidelines revision); `6` others inspected & ruled out. |
| 2 | Both rescheduled pairs (`SBI` 3/3 & `RELCAPITAL`/`MFSL` 1/1) deduplicated | **PASS** | Recorded once at actual effective dates (`2017-03-16`, `2017-09-05`), linked to parent semi-annual notices (`ANOM_2017_01`, `ANOM_2017_02`). |
| 3 | All `11` PDFs & `20` legacy bhavcopies archived & SHA-256 verified | **PASS** | `31 / 31` OK, `0` missing, `0` mismatches, `0` cross-year overlap. |
| 4 | All `124` 2017 events extracted & direction-strictly reconciled | **PASS** | `62` ADD / `62` REM, `124/124 VERIFIED_IDENTITY`, `0` ambiguous/mismatch/missing, `0` duplicate IDs. |
| 5 | Legacy 13-column schema validated across all 20 bhavcopies | **PASS** | `0` bad OHLC, `0` duplicate `(ISIN, series)`, `0` nulls. |
| 6 | Non-`EQ` removals preserved honestly (`NITINFIRE` [`BE`], `SHILPI` [`BZ`]) | **PASS** | Logged in `PHASE_11_4_9_2017_ANOMALY_REGISTER.csv`. |
| 7 | Existing `1,001` events & `149` files (2018–2026) untouched & `PENDING_REVIEW` | **PASS** | Combined **`180/180` files intact**, **`1,125/1,125 PENDING_REVIEW`**, `0` approved, `0` registry-accepted. |
| 8 | `TATACOFFEE` `NSE/CML/60172` `MEDIUM` defect preserved open | **PASS** | `DEF_11_4_9_01` (`OPEN_DOCUMENTED`). |
| 9 | Tests verified | **PASS** | Recorded verbatim in `PHASE_11_4_9_TEST_RESULTS.md`. |
