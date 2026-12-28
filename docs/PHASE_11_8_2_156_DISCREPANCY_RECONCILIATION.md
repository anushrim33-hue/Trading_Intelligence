# Phase 11.8.2 — 156 Discrepancy Reconciliation Report

**Date:** `2026-12-28`  
**Register:** [`PHASE_11_8_2_DISCREPANCY_EVIDENCE_REGISTER.csv`](PHASE_11_8_2_DISCREPANCY_EVIDENCE_REGISTER.csv) (`156` rows)  
**Corporate-Action Links:** [`PHASE_11_8_2_CORPORATE_ACTION_LINKS.csv`](PHASE_11_8_2_CORPORATE_ACTION_LINKS.csv) (`35` pairs)

| Classification | Rows | % of 156 | Explanation |
| :--- | ---: | ---: | :--- |
| **`INTRA_WINDOW_ADD_AND_REM`** | `72` (`36` pairs) | `46.15%` | Added **and** removed within the same snapshot window (net delta = `0`). |
| **`ISIN_CHANGE_SAME_SYMBOL_CANDIDATE`** | `70` (`35` pairs) | `44.87%` | Exact same symbol changed ISIN between consecutive anchor snapshots (splits/mergers/face-value changes; flagged for circular verification). |
| **`TIMING_OR_REVOCATION_REVIEW_NEEDED`** | `10` | `6.41%` | Linked directly to existing event IDs in the `1,125`-event ledger. |
| **`UNRESOLVED_NEEDS_PRIMARY_NOTICE`** | **`4`** | **`2.56%`** | Retained explicitly without guessing or inventing events. |
| **Total** | **`156`** | **`100.00%`** | **`152 / 156` (`97.44%`) deterministically classified!** |

All `1,125 / 1,125` original events remain untouched and strictly `PENDING_REVIEW`.
