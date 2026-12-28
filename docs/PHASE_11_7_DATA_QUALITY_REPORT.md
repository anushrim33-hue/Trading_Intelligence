# Phase 11.7 — Data Quality Report (Remediated)

**Date:** `2026-12-28`

## Independent Verification of 128 Archived ZIPs
| Metric | Result |
| :--- | ---: |
| Total ZIP files inspected (`testzip()` + full parse) | `128` |
| Unique SHA-256 hashes | `128` |
| Duplicate SHA-256 files | `0` |
| `ACQUIRED_AND_VERIFIED` | `128` |
| `ZIP_INVALID` / `SCHEMA_INVALID` | `0` / `0` |

## Row-Level Reconciliation (Zero Silent Data Loss)
| Metric | Count |
| :--- | ---: |
| Total raw rows read | `304,123` |
| Clean canonical rows | `304,110` |
| Quarantined rows | `13` (`0.0043%`) |
| Exact check (`clean + quarantined == raw`) | **`304,110 + 13 = 304,123` (PASS)** |
| Quarantined rows in `EQ`, `BE`, `BZ`, and all non-`T0` series | **`0`** |
| Quarantined rows in **`T0`** settlement series | **`13` (`100%`)** |
| Duplicate `(ISIN, trade_date, series)` keys | `0` |

## Forensic Audit of All 13 Quarantined Rows
Full original raw records are preserved unmodified in [`PHASE_11_7_QUARANTINED_ROWS_AUDIT.json`](PHASE_11_7_QUARANTINED_ROWS_AUDIT.json).

**Root Cause (Verified, Not Auto-Repaired):** All `13 / 13` rows belong to NSE's optional **`T0`** same-day settlement series (volume `1` to `2,500`), where NSE's published closing price is anchored to the reference/equilibrium closing price rather than strictly bounded by the sparse `T0` intraday `[Low, High]` range.

| Date | Format | File | Row | Symbol | ISIN | Series | O | H | L | C | Vol |
| :--- | :--- | :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 255 | `ASHOKLEY` | `INE208A01029` | `T0` | 170 | 171 | 170 | 171.25 | 2 |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 626 | `DIVISLAB` | `INE361B01024` | `T0` | 3400 | 3402 | 3400 | 3445.3 | 4 |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 1392 | `LICHSGFIN` | `INE115A01026` | `T0` | 608 | 608 | 608 | 610.95 | 2 |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 1429 | `LTIM` | `INE214T01019` | `T0` | 4940 | 4940 | 4940 | 4938.4 | 1 |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 1665 | `NESTLEIND` | `INE239A01024` | `T0` | 2580 | 2580 | 2580 | 2622.35 | 2 |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 1726 | `NMDC` | `INE584A01023` | `T0` | 203 | 203.5 | 202 | 201.75 | 6 |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 1772 | `ONGC` | `INE213A01029` | `T0` | 263 | 263 | 263 | 268.05 | 1 |
| `2024-03-28` | `LEGACY_13COL` | `cm28MAR2024bhav.csv.zip` | 2563 | `UNIONBANK` | `INE692A01016` | `T0` | 153 | 153 | 153 | 153.5 | 2500 |
| `2025-03-28` | `CM_UDIFF_34COL` | `BhavCopy_NSE_CM_0_0_0_20250328_F_0000.csv.zip` | 1803 | `NCC` | `INE868B01028` | `T0` | 209.00 | 209.00 | 209.00 | 209.48 | 1 |
| `2025-09-29` | `CM_UDIFF_34COL` | `BhavCopy_NSE_CM_0_0_0_20250929_F_0000.csv.zip` | 1714 | `MANAPPURAM` | `INE522D01027` | `T0` | 279.00 | 279.00 | 279.00 | 282.75 | 1000 |
| `2025-09-30` | `CM_UDIFF_34COL` | `BhavCopy_NSE_CM_0_0_0_20250930_F_0000.csv.zip` | 1877 | `NATIONALUM` | `INE139A01034` | `T0` | 212.86 | 212.86 | 212.86 | 213.87 | 1 |
| `2025-09-30` | `CM_UDIFF_34COL` | `BhavCopy_NSE_CM_0_0_0_20250930_F_0000.csv.zip` | 2760 | `TATASTEEL` | `INE081A01020` | `T0` | 170.00 | 170.00 | 170.00 | 168.77 | 1 |
| `2025-09-30` | `CM_UDIFF_34COL` | `BhavCopy_NSE_CM_0_0_0_20250930_F_0000.csv.zip` | 3076 | `WIPRO` | `INE075A01022` | `T0` | 240.00 | 240.00 | 240.00 | 239.37 | 1 |

## ISIN-Level Coverage Stats
- **Unique ISINs observed:** **`6,423`** (`658` with symbol transitions).
- **No index membership inferred from bhavcopy presence.**
