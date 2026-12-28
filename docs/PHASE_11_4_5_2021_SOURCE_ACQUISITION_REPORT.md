# Phase 11.4.5 — 2021 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Complete 2021 NSE Indices press-release archive (`83` press releases scanned) → **`6` official Nifty 500 PDFs** (`2` semi-annual + `1` REIT revocation/revision superseding Aug 23 + `3` ad-hoc corporate-action notices) + **`10` matching official legacy NSE bhavcopies**.  
**Review Posture:** All **`100` 2021 events** and all **`637` combined 2021–2026 events** remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero registry admissions. Existing 2022–2026 baseline (`537` events, `54` files) untouched.

---

## 1. Summary Metrics

| Metric | Count |
| :--- | ---: |
| Official 2021 Press Releases Scanned | `83` |
| Equity Replacement / Guidelines PDFs Inspected | `10` (`6` affect Nifty 500; `4` ruled out) |
| Official Nifty 500 PDFs Archived | **`6`** (`ind_prs23082021.pdf` superseded by `ind_prs15092021.pdf`) |
| Official Legacy NSE Bhavcopy ZIPs Archived | **`10`** |
| Effective 2021 Events Extracted | **`100`** (`50` `ADDITION`, `50` `REMOVAL`) |
| `VERIFIED_IDENTITY` | **`100`** (`100%`) |
| `AMBIGUOUS` / `MISMATCH` / `MISSING_EVIDENCE` / `NOT_VERIFIABLE` | **`0`** |
| Non-`EQ` (`BE`-Series) Additions Preserved | **`5`** (`HEMIPROP`, `CGPOWER`, `HGS`, `PRAJIND`, `TTML`) |
| Duplicate `event_id`s | **`0`** |
| Hash Overlap with 2022–2026 Archives | **`0`** |
| **`PENDING_REVIEW`** | **`100`** (`0` approved, `0` registry-accepted) |

---

## 2. Official 2021 Nifty 500 Notice Breakdown

Full SHA-256 hashes, URLs, and byte sizes recorded in `docs/PHASE_11_4_5_2021_OFFICIAL_NOTICE_INVENTORY.csv` and `data/manifests/phase_11_4_5_2021_evidence_manifest.json`:

1. `ind_prs23022021.pdf` (`2021-02-23`, close `2021-03-30`, eff `2021-03-31`) — **Semi-Annual:** `24` REM / `24` ADD (`48`)
2. `ind_prs22042021.pdf` (`2021-04-22`, close `2021-04-28`, eff `2021-04-29`) — **Ad-Hoc (`GHCL` demerger, `TATASTLBSL` amalgamation):** `2` REM / `2` ADD (`4`)
3. `ind_prs15062021.pdf` (`2021-06-15`, close `2021-06-29`, eff `2021-06-30`) — **Ad-Hoc (`MOTHERSUMI` demerger):** `1` REM / `1` ADD (`2`)
4. `ind_prs23082021.pdf` (`2021-08-23`, close `2021-09-29`, eff `2021-09-30`) — **Superseded Semi-Annual:** archived immutably (`0` active events; REIT inclusions `BIRET`, `EMBASSY`, `MINDSPACE` revoked and `GILLETTE` exclusion dropped by `ind_prs15092021.pdf`)
5. `ind_prs15092021.pdf` (`2021-09-15`, close `2021-09-29`, eff `2021-09-30`) — **Revised Semi-Annual (supersedes Aug 23):** `22` REM / `22` ADD (`44`)
6. `ind_prs22102021.pdf` (`2021-10-22`, close `2021-10-28`, eff `2021-10-29`) — **Ad-Hoc (`GMRINFRA` demerger):** `1` REM / `1` ADD (`2`)

---

## 3. Legacy Bhavcopy Schema Quality (All 10 Files)

Full metrics in `docs/PHASE_11_4_5_2021_BHAVCOPY_SCHEMA_AUDIT.csv`:
- All 10 files use the **Legacy 13-column CSV** format (`14` raw header slots with `1` trailing empty `,`).
- **`0`** bad OHLC rows, **`0`** duplicate `(ISIN, series)` keys, **`0`** null/blank required fields across all 10 sessions.
