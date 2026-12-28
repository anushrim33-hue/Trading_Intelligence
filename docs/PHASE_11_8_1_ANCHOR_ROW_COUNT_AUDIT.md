# Phase 11.8.1 — Anchor Row Count Audit (`501`-Row Investigation)

**Date:** `2026-12-28`  
**Conclusion:** **`LEGITIMATE_CONSTITUENTS_CONFIRMED` (Zero Duplicates, Zero Extraction Artifacts)**

## Findings Across All `8` Official PDFs
- Every snapshot contains **`501` unique symbols** and **`501` unique ISINs** (`0` duplicates, `0` headers/footers/artifacts).
- **Why `501` instead of `500`?** Every single one of the `8` snapshots includes **`TATAMTRDVR`** (Tata Motors Differential Voting Rights shares) alongside ordinary `TATAMOTORS`. Under NSE Indices methodology, ordinary + DVR shares count as **1 issuer / 2 equity securities**, yielding **`501` constituents**.
- **Bonus Audit Defect Caught & Fixed:** The initial Phase 11.8 extractor swapped the column labels `index_mcap_cr` and `weight_pct` (PDF order is `Close Price | Index Mcap (Rs. Crores) | Weightage (%)`). Swapped back in all `8` JSON snapshots and `PHASE_11_8_VERIFIED_ANCHOR_REGISTER.csv`.

## Weight-Sum Sanity Check (Post-Fix)
| Snapshot Date | Count | Unique Sym | Unique ISIN | DVR Present | Weight Sum |
| :--- | ---: | ---: | ---: | :--- | ---: |
| `2016-12-30` | 501 | 501 | 501 | `TATAMTRDVR` | **`100.01%`** |
| `2017-01-31` | 501 | 501 | 501 | `TATAMTRDVR` | **`100.05%`** |
| `2017-12-29` | 501 | 501 | 501 | `TATAMTRDVR` | **`99.89%`** |
| `2018-12-31` | 501 | 501 | 501 | `TATAMTRDVR` | **`99.95%`** |
| `2019-12-31` | 501 | 501 | 501 | `TATAMTRDVR` | **`100.03%`** |
| `2020-12-31` | 501 | 501 | 501 | `TATAMTRDVR` | **`100.01%`** |
| `2021-12-31` | 501 | 501 | 501 | `TATAMTRDVR` | **`100.01%`** |
| `2022-03-31` | 501 | 501 | 501 | `TATAMTRDVR` | **`100.05%`** |
