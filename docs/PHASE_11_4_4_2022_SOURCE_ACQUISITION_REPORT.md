# Phase 11.4.4 — 2022 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Complete 2022 NSE Indices press-release archive (`103` press releases scanned) → **`10` official Nifty 500 PDFs** (`2` semi-annual + `8` intervening ad-hoc/corporate-action notices) + **`16` matching official legacy NSE bhavcopies**.  
**Review Posture:** All **`124` 2022 events** remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero registry admissions. Existing 2023–2026 evidence (`413` events, `28` files) untouched.

---

## 1. Summary Metrics

| Metric | Count |
| :--- | ---: |
| Official 2022 Press Releases Scanned | `103` |
| Equity Replacement PDFs Inspected | `16` (`10` affect Nifty 500; `6` do not) |
| Official Nifty 500 PDFs Archived | **`10`** (`2` semi-annual + `8` intervening) |
| Official Legacy NSE Bhavcopy ZIPs Archived | **`16`** |
| Total 2022 Events Extracted | **`124`** (`62` `ADDITION`, `62` `REMOVAL`) |
| `VERIFIED_IDENTITY` | **`124`** (`100%`) |
| `AMBIGUOUS` / `MISMATCH` / `MISSING_EVIDENCE` / `NOT_VERIFIABLE` | **`0`** |
| Non-`EQ` (`BE`-Series) Additions Preserved | **`2`** (`BCG`, `PATANJALI`) |
| Duplicate `event_id`s | **`0`** |
| Hash Overlap with 2023–2026 Archives | **`0`** |
| **`PENDING_REVIEW`** | **`124`** (`0` approved, `0` registry-accepted) |

---

## 2. Official 2022 Nifty 500 Notice Breakdown

Full SHA-256 hashes, URLs, and sizes recorded in `docs/PHASE_11_4_4_2022_OFFICIAL_NOTICE_INVENTORY.csv` and `data/manifests/phase_11_4_4_2022_evidence_manifest.json`:

1. `ind_prs24022022_1.pdf` (`2022-02-24`, close `2022-03-30`, eff `2022-03-31`) — **Semi-Annual:** `32` REM / `32` ADD (`64`)
2. `ind_prs05042022_1.pdf` (`2022-04-05`, close `2022-04-11`, eff `2022-04-12`) — **Demerger (`BEML`):** `1` REM (`BEML`) / `1` ADD (`CGCL`)
3. `ind_prs06042022.pdf` (`2022-04-06`, close `2022-04-06`, eff `2022-04-07`) — **Capital Reduction (`SUPPETRO`):** `1` REM (`SUPPETRO`) / `1` ADD (`MTARTECH`)
4. `ind_prs05042022.pdf` (`2022-04-05`, close `2022-05-02`, eff `2022-05-04`) — **Demerger (`AARTIIND`):** `1` REM (`AARTIIND`) / `1` ADD (`GMRINFRA`)
5. `ind_prs24052022.pdf` (`2022-05-24`, close `2022-05-30`, eff `2022-05-31`) — **Amalgamation (`JSLHISAR`):** `1` REM (`JSLHISAR`) / `1` ADD (`TRIVENI`)
6. `ind_prs11072022.pdf` (`2022-07-11`, close `2022-08-05`, eff `2022-08-08`) — **Corporate Actions:** `3` REM (`NMDC`, `PEL`, `SHRIRAMCIT`) / `3` ADD (`CAMPUS`, `DELHIVERY`, `LICI`)
7. `ind_prs01092022.pdf` (`2022-09-01`, close `2022-09-29`, eff `2022-09-30`) — **Semi-Annual:** `18` REM / `18` ADD (`36`; `MINDTREE` amalgamation footnote preserved)
8. `ind_prs16092022.pdf` (`2022-09-16`, close `2022-09-29`, eff `2022-09-30`) — **Amalgamation (`EQUITAS`):** `1` REM (`EQUITAS`) / `1` ADD (`SHOPERSTOP`)
9. `ind_prs06122022.pdf` (`2022-12-06`, close `2022-12-29`, eff `2022-12-30`) — **Demergers:** `3` REM (`ALLCARGO`, `NIITLTD`, `SCI`) / `3` ADD (`BEML`, `LEMONTREE`, `UCOBANK`)
10. `ind_prs22122022.pdf` (`2022-12-22`, close `2022-12-29`, eff `2022-12-30`) — **Demerger (`SAREGAMA`):** `1` REM (`SAREGAMA`) / `1` ADD (`RAINBOW`)

---

## 3. Legacy Bhavcopy Schema Quality (All 16 Files)

Full metrics in `docs/PHASE_11_4_4_2022_BHAVCOPY_SCHEMA_AUDIT.csv`:
- All 16 files use the **Legacy 13-column CSV** format (`14` raw header slots with `1` trailing empty `,`).
- **`0`** bad OHLC rows, **`0`** duplicate `(ISIN, series)` keys, **`0`** null/blank required fields across all 16 sessions.
