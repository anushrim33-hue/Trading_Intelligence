# Phase 11.4.3 — 2023 Historical Evidence Acquisition Report

**Project:** Trading Intelligence System  
**Generated (UTC):** `2026-12-28T06:21:23.394733+00:00`  
**Budget:** ₹0 (official public sources only)  
**Scope:** Both 2023 semi-annual Nifty 500 reconstitution reviews (March & September 2023) plus intervening official Nifty 500 notice (`JIOFIN` exclusion).  
**Review & Safety Posture:** All `77` extracted events remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero registry admissions. Existing 2024, 2025, and 2026 evidence archives are untouched (`0` hash overlaps).

---

## 1. Executive Summary

| Metric | March 2023 Cycle | Sep 2023 Ad-Hoc (`JIOFIN`) | Sep 2023 Cycle | 2023 Total |
| :--- | ---: | ---: | ---: | ---: |
| Official PDFs Acquired | 1 | 1 | 1 | **3** |
| Official NSE Bhavcopy ZIPs (`LEGACY`) | 2 | 1 | 2 | **5** |
| Exclusions (`REMOVAL`) | 20 | 1 | 18 | **39** |
| Inclusions (`ADDITION`) | 20 | 0 | 18 | **38** |
| **Total Events Extracted** | **40** | **1** | **36** | **77** |
| `VERIFIED_IDENTITY` | 40 | 1 | 36 | **77** |
| Non-`EQ` Series Events | 0 | 0 | 0 | **0** |
| `CONFLICTING_IDENTITY` / `NOT_FOUND` / `UNRESOLVED` | 0 | 0 | 0 | **0** |
| **`PENDING_REVIEW`** | **40** | **1** | **36** | **77** |
| Human-Approved / Registry-Accepted | 0 | 0 | 0 | **0** |
| Hash Overlap with 2024–2026 Archives | — | — | — | **0** |

---

## 2. Official Press Release PDFs (Immutable Archive)

Archived under `data/raw/nifty_indices/evidence_archive/2023/`:

| Source ID | Filename | Publication Date | Close-of Date | Effective Date | Size (bytes) | SHA-256 | Official URL |
| :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| `NSEI_PR_20230217_N500` | `ind_prs17022023_1.pdf` | `2023-02-17` | `2023-03-29` | `2023-03-31` | `546,885` | `fc55cd8916629df82b94a31e03c050b096bcbf98bcd1fb6e700c3223e93b8cbe` | https://www.niftyindices.com/Press_Release/ind_prs17022023_1.pdf |
| `NSEI_PR_20230817_N500` | `ind_prs17082023.pdf` | `2023-08-17` | `2023-09-28` | `2023-09-29` | `464,413` | `0b9a68a6144c07a2d2063a066c7dc20a767736740b7204e72d66ddeee3936daf` | https://www.niftyindices.com/Press_Release/ind_prs17082023.pdf |
| `NSEI_PR_20230905_JIOFIN_ADHOC` | `ind_prs05092023.pdf` | `2023-09-05` | `2023-09-06` | `2023-09-07` | `112,102` | `b8b7f5638efcc5e40c7dd04856b5aac5ec82fa8f43c7a6f285f6f3bd2aeae3f4` | https://www.niftyindices.com/Press_Release/ind_prs05092023.pdf |

### Intervening Notices Checked (Non-Nifty 500)
- **Feb 17 – Mar 31, 2023:** Checked `ind_prs21022023.pdf` (Feb 21 — Nifty SME Emerge & `Nifty500 Shariah` only) and `ind_prs06032023.pdf` (Mar 6 — strategy indices & `Nifty500 Shariah` only). No intervening `Nifty 500` revision or revocation found.
- **Aug 17 – Sep 29, 2023:** Found and archived **`ind_prs05092023.pdf`** (`JIOFIN` ad-hoc exclusion from Nifty 500 w.e.f. `2023-09-07`). Also checked `ind_prs23082023.pdf` and `ind_prs15092023.pdf` (`Nifty500 Shariah` / strategy indices only).

### Preserved Footnotes & Special Context
- **`TATACOFFEE` (`2023-03` `REMOVAL`):** PDF footnote preserved verbatim: *"On account of proposed scheme of arrangement for demerger"*.
- **`JIOFIN` (`2023-09-ADHOC` `REMOVAL`):** Excluded effective `2023-09-07` (close of `2023-09-06`) after failing to hit price bands on `2023-09-04` and `2023-09-05` following its demerger listing on `2023-08-21`.
- **March 2023 holiday gap:** March 30, 2023 was an NSE trading holiday (Ram Navami), matching the PDF's explicit `"effective from March 31, 2023 (close of March 29, 2023)"`.

---

## 3. Official NSE Historical Equity Bhavcopies (`LEGACY` 13-Column CSV)

Archived under `data/raw/nse/identity_evidence/2023/`:

| Trading Date | Format | Filename | Rows | Equity-like Rows | Duplicate `(ISIN, series)` | Size (bytes) | SHA-256 |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `2023-03-29` | `LEGACY` | `cm29MAR2023bhav.csv.zip` | `2,387` | `2,152` | `0` | `89,182` | `69af4bdac3c3fcaedc9387969b60ff2bcc9a2a80d64e8a604ea4bcac92471cae` |
| `2023-03-31` | `LEGACY` | `cm31MAR2023bhav.csv.zip` | `2,403` | `2,148` | `0` | `89,736` | `adfaa4e4804d205e786f71fb6871f85d8031053778b639722418d08209b125d9` |
| `2023-09-06` | `LEGACY` | `cm06SEP2023bhav.csv.zip` | `2,526` | `2,253` | `0` | `95,020` | `a8eaa90504b1a054dd386d968fc922bda3ec2ff187f679de1b87f79c66b952bd` |
| `2023-09-28` | `LEGACY` | `cm28SEP2023bhav.csv.zip` | `2,517` | `2,257` | `0` | `94,592` | `840b6dbf348faa156fa2f84b326126cf008a7826ea2416803fa610e258effd31` |
| `2023-09-29` | `LEGACY` | `cm29SEP2023bhav.csv.zip` | `2,515` | `2,252` | `0` | `94,151` | `93a73164dd27a671b30e1080b36d05982a78193497c92a4cf867f14ed14fad81` |

---

## 4. Aggregate Historical Coverage (2023–2026)

Updated in `docs/PHASE_11_4_COVERAGE_GAP_MATRIX.csv`:

| Year | Semi-Annual Cycles | Events Extracted | Identities Verified | Pending Review | Human-Approved | Registry-Accepted | Ad-Hoc Covered | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| 2017–2022 | 0 / 12 | 0 | 0 | 0 | 0 | 0 | NO | `MISSING` |
| **2023** | **2 / 2** | **77** | **77** | **77** | **0** | **0** | `PARTIAL` (`JIOFIN`) | `IDENTITY_ONLY_PENDING_REVIEW` |
| **2024** | **2 / 2** | **124** | **124** | **124** | **0** | **0** | `PARTIAL` (`ind_prs19032024`) | `IDENTITY_ONLY_PENDING_REVIEW` |
| **2025** | **2 / 2** | **96** | **96** | **96** | **0** | **0** | `NO` | `IDENTITY_ONLY_PENDING_REVIEW` |
| **2026** | **2 / 2** | **116** | **116** | **116** | **0** | **0** | `NO` | `IDENTITY_ONLY_PENDING_REVIEW` |
| **Total (2023–2026)** | **8 / 8** | **413** | **413** | **413** | **0** | **0** | Partial | Identity evidence only |

---

## 5. Deliverables & Safety Confirmation

- `docs/PHASE_11_4_3_2023_ACQUISITION_REPORT.md`
- `docs/PHASE_11_4_3_2023_IDENTITY_RECONCILIATION.csv` (`77` rows)
- `docs/PHASE_11_4_3_2023_EVIDENCE_MANIFEST.json` & `data/manifests/phase_11_4_3_2023_evidence_manifest.json`
- `docs/PHASE_11_4_COVERAGE_GAP_MATRIX.csv` (updated for 2023 and 2024 reconciled count `124`)

**Safety checks:** Zero modifications to 2024–2026 evidence (`0` hash overlaps), zero guessed ISINs, zero auto-approvals, zero models trained, zero factor performance calculated, Phase 11.5 and 2022 acquisition **not** started.
