# Phase 11.4.6 — 2020 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Scope:** Complete 2020 NSE Indices press-release archive (`82` press releases scanned) → **`14` official Nifty 500 PDFs** (`6` COVID-19 deferment/nullification notices + `8` active replacement notices covering `9` effective sections) + **`16` matching official legacy NSE bhavcopies**.  
**Review Posture:** All **`104` 2020 events** and all **`741` combined 2020–2026 events** remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero registry admissions. Existing 2021–2026 baseline (`637` events, `70` files) untouched.

---

## 1. Summary Metrics

| Metric | Count |
| :--- | ---: |
| Official 2020 Press Releases Scanned | `82` |
| Official Nifty 500 PDFs Archived | **`14`** (`6` COVID-19 deferment/nullification + `8` active) |
| Official Legacy NSE Bhavcopy ZIPs Archived | **`16`** |
| Effective 2020 Events Extracted | **`104`** (`52` `ADDITION`, `52` `REMOVAL`) |
| `VERIFIED_IDENTITY` | **`104`** (`100%`) |
| `AMBIGUOUS` / `MISMATCH` / `MISSING_EVIDENCE` / `NOT_VERIFIABLE` | **`0`** |
| Non-`EQ` (`BE`-Series) Removals Preserved | **`4`** (`GAYAPROJ`, `IBULISL`, `JISLJALEQS`, `RELCAPITAL`) |
| Duplicate `event_id`s | **`0`** |
| Hash Overlap with 2021–2026 Archives | **`0`** |
| **`PENDING_REVIEW`** | **`104`** (`0` approved, `0` registry-accepted) |

---

## 2. COVID-19 Reconstitution Nullification & Re-Initiation Chain

All six superseded/deferment notices are archived immutably under `data/raw/nifty_indices/evidence_archive/2020/` with **`0` active events** (no double counting!):
- `ind_prs18022020.pdf` (`2020-02-18`) — Original March 27 review *(nullified May 13)*
- `ind_prs12032020.pdf` (`2020-03-12`) — SEBI norms March 27 *(nullified May 13)*
- `ind_prs19032020.pdf` (`2020-03-19`) — Yes Bank vacancy March 27 *(nullified May 13)*
- `ind_prs23032020.pdf` (`2020-03-23`) — COVID-19 deferment of periodic rebalancing
- `ind_prs25032020.pdf` (`2020-03-25`) — 21-day nationwide lockdown deferment
- `ind_prs13052020.pdf` (`2020-05-13`) — Official **nullification** & re-initiation to `2020-06-26` (close `2020-06-25`)
- **Executed H1 Review:** `ind_prs10062020.pdf` (`2020-06-10`, eff `2020-06-26`): `25` REM / `25` ADD (**`50`** events)

## 3. Active 2020 Nifty 500 Notices (`104` Effective Events)

Full SHA-256 hashes, URLs, and sizes recorded in `docs/PHASE_11_4_6_2020_OFFICIAL_NOTICE_INVENTORY.csv` and `data/manifests/phase_11_4_6_2020_evidence_manifest.json`:
1. `ind_prs09012020.pdf` (`2020-01-16`): `SUVEN` → `TATASTLBSL` (`2`)
2. `ind_prs16032020.pdf` (`2020-03-19`): `YESBANK` → `SWSOLAR` (`2`, Reconstruction Scheme — NOT nullified)
3. `ind_prs10062020.pdf` (`2020-06-26`): Executed H1 semi-annual (`50`)
4. `ind_prs02072020_1.pdf` (`2020-07-31`): `VEDL` → `SBICARD` (`2`, proposed voluntary delisting)
5. `ind_prs20082020.pdf` (`2020-09-25`): H2 semi-annual (`34`; footnotes preserved for `ADANIPOWER`, `HEXAWARE`, `JUBILANT`)
6. `ind_prs07092020.pdf` Sec A.1 (`2020-09-14`): `ASAHIINDIA` → `JTEKTINDIA` (`2`, Z-category shift)
7. `ind_prs07092020.pdf` Sec D.1 (`2020-09-25`): `4` REM / `4` ADD (`8`, SEBI impact cost)
8. `ind_prs26102020.pdf` (`2020-11-02`): `ALLCARGO` → `NETWORK18` (`2`, proposed voluntary delisting)
9. `ind_prs18112020.pdf` (`2020-11-25`): `INFIBEAM` → `MAHINDCIE` (`2`, proposed demerger)

## 4. Legacy Bhavcopy Schema Quality (All 16 Files)

Full metrics in `docs/PHASE_11_4_6_2020_BHAVCOPY_SCHEMA_AUDIT.csv`: **`0`** bad OHLC rows, **`0`** duplicate `(ISIN, series)` keys, **`0`** null/blank required fields.
