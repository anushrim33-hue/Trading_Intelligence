# Phase 11.8 — Anchor Snapshot Extraction Report

**Date:** `2026-12-28`  
**Output Directory:** `data/processed/historical_universe/anchors/`  
**Register:** [`PHASE_11_8_VERIFIED_ANCHOR_REGISTER.csv`](PHASE_11_8_VERIFIED_ANCHOR_REGISTER.csv)  
**Conflicts CSV:** [`PHASE_11_8_ANCHOR_IDENTITY_CONFLICTS.csv`](PHASE_11_8_ANCHOR_IDENTITY_CONFLICTS.csv) (`0` conflict rows!)

## Summary Results
- **PDFs successfully parsed:** **`8 / 8`**
- **Original ZIP SHA-256 verification:** **`8 / 8` PASS** (zero re-downloads, zero modifications)
- **Constituent rows extracted:** **`4,008`** (`501` constituents per snapshot across all 8 official PDFs)
- **Verified historical ISINs:** **`4,008 / 4,008` (`100.00%`)**
- **Unresolved identities:** **`0`** (`0` `AMBIGUOUS_IDENTITY`, `0` `MISSING_ISIN`, `0` `CONFLICTED_IDENTITY`)
- **Duplicate symbols / duplicate ISINs:** **`0` / `0`** across all 8 snapshots
- **`VERIFIED_ANCHOR` snapshots (exact-date bhavcopy match):** **`7 / 8`**
  - `2016-12-30` is conservatively marked **`PARTIAL_IDENTITY_REVIEW_NEEDED`** solely because our bhavcopy archive begins `2017-01-02` (nearest next session).

| Snapshot Date | PDF | Rows | Verified ISINs | Unresolved | Exact Date Match | Status |
| :--- | :--- | ---: | ---: | ---: | :--- | :--- |
| `2016-12-30` | `nifty500_Dec2016.pdf` | 501 | 501 | 0 | `NO_NEAREST_NEXT` (`2017-01-02`) | `PARTIAL_IDENTITY_REVIEW_NEEDED` |
| `2017-01-31` | `nifty500_Jan2017.pdf` | 501 | 501 | 0 | `YES` | **`VERIFIED_ANCHOR`** |
| `2017-12-29` | `NIFTY_500_Dec2017.pdf` | 501 | 501 | 0 | `YES` | **`VERIFIED_ANCHOR`** |
| `2018-12-31` | `NIFTY_500_Dec2018.pdf` | 501 | 501 | 0 | `YES` | **`VERIFIED_ANCHOR`** |
| `2019-12-31` | `NIFTY_500_Dec2019.pdf` | 501 | 501 | 0 | `YES` | **`VERIFIED_ANCHOR`** |
| `2020-12-31` | `NIFTY_500_Dec2020.pdf` | 501 | 501 | 0 | `YES` | **`VERIFIED_ANCHOR`** |
| `2021-12-31` | `NIFTY_500_Dec2021.pdf` | 501 | 501 | 0 | `YES` | **`VERIFIED_ANCHOR`** |
| `2022-03-31` | `NIFTY_500_Mar2022.pdf` | 501 | 501 | 0 | `YES` | **`VERIFIED_ANCHOR`** |

No ISINs or constituents were fabricated. All JSON snapshots preserve full source ZIP/PDF SHA-256 provenance and bhavcopy identity-evidence filenames.
