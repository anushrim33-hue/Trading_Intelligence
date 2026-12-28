# Phase 11.4.3.1 — Comprehensive 2023 Historical Evidence Audit

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Audit Verdict:** **`PASS`** *(0 CRITICAL defects, 0 HIGH unresolved defects, 2 MEDIUM documented evidence-enrichment items, 2 LOW housekeeping/env notes)*  
**Review Posture:** All **`77` 2023 events** and all **`413` combined 2023–2026 events** remain strictly **`PENDING_REVIEW`**. Zero auto-approvals, zero auto-rejections, zero registry admissions.

---

## 1. Distinction of Verification Dimensions

| Dimension | Status | Meaning |
| :--- | :--- | :--- |
| **Source Integrity** | **`VERIFIED_SOURCE`** | All `3` 2023 PDFs and `5` legacy bhavcopy ZIPs match their SHA-256 checksums on disk (`8/8` OK). |
| **Identity Verification** | **`VERIFIED_IDENTITY`** | All `77/77` events resolve uniquely and direction-strictly to an official NSE historical `ISIN` (`EQ`). |
| **Event Direction Verification** | **`VERIFIED_EVENT_DIRECTION`** | `39` removals checked on pre-effective sessions; `38` additions checked on effective sessions (`0` mismatches). |
| **Membership Verification** | **`NOT_YET_APPROVED`** | Identity verification is **not** membership approval. No event is admitted into `HistoricalUniverseRegistry`. |
| **Human Approval** | **`PENDING_REVIEW`** | `77/77` (2023) and `413/413` (2023–2026) await explicit human sign-off. |
| **Software Test Results** | **`VERIFIED`** | Full pytest suite and reconciliation tests reported verbatim in `PHASE_11_4_3_1_TEST_RESULTS.md`. |
| **Empirical Trading Validation** | **`NOT_STARTED`** | Zero models trained, zero factor performance calculated, no live broker connected. |

---

## 2. Baseline Inventory (Recalculated Directly From Disk)

| File | Relative Path | Size (bytes) | SHA-256 | Pub Date | Effective Date | Events |
| :--- | :--- | ---: | :--- | :--- | :--- | ---: |
| `ind_prs17022023_1.pdf` | `data/raw/nifty_indices/evidence_archive/2023/ind_prs17022023_1.pdf` | `546,885` | `fc55cd8916629df82b94a31e03c050b096bcbf98bcd1fb6e700c3223e93b8cbe` | `2023-02-17` | `2023-03-31` | `40` |
| `ind_prs17082023.pdf` | `data/raw/nifty_indices/evidence_archive/2023/ind_prs17082023.pdf` | `464,413` | `0b9a68a6144c07a2d2063a066c7dc20a767736740b7204e72d66ddeee3936daf` | `2023-08-17` | `2023-09-29` | `36` |
| `ind_prs05092023.pdf` | `data/raw/nifty_indices/evidence_archive/2023/ind_prs05092023.pdf` | `112,102` | `b8b7f5638efcc5e40c7dd04856b5aac5ec82fa8f43c7a6f285f6f3bd2aeae3f4` | `2023-09-05` | `2023-09-07` | `1` |
| `cm29MAR2023bhav.csv.zip` | `data/raw/nse/identity_evidence/2023/cm29MAR2023bhav.csv.zip` | `89,182` | `69af4bdac3c3fcaedc9387969b60ff2bcc9a2a80d64e8a604ea4bcac92471cae` | — | `2023-03-29` | Pre-eff Mar |
| `cm31MAR2023bhav.csv.zip` | `data/raw/nse/identity_evidence/2023/cm31MAR2023bhav.csv.zip` | `89,736` | `adfaa4e4804d205e786f71fb6871f85d8031053778b639722418d08209b125d9` | — | `2023-03-31` | Eff Mar |
| `cm06SEP2023bhav.csv.zip` | `data/raw/nse/identity_evidence/2023/cm06SEP2023bhav.csv.zip` | `95,020` | `a8eaa90504b1a054dd386d968fc922bda3ec2ff187f679de1b87f79c66b952bd` | — | `2023-09-06` | Pre-eff `JIOFIN` |
| `cm28SEP2023bhav.csv.zip` | `data/raw/nse/identity_evidence/2023/cm28SEP2023bhav.csv.zip` | `94,592` | `840b6dbf348faa156fa2f84b326126cf008a7826ea2416803fa610e258effd31` | — | `2023-09-28` | Pre-eff Sep |
| `cm29SEP2023bhav.csv.zip` | `data/raw/nse/identity_evidence/2023/cm29SEP2023bhav.csv.zip` | `94,151` | `93a73164dd27a671b30e1080b36d05982a78193497c92a4cf867f14ed14fad81` | — | `2023-09-29` | Eff Sep |

- **Manifest parity:** `data/manifests/phase_11_4_3_2023_evidence_manifest.json` == `docs/PHASE_11_4_3_2023_EVIDENCE_MANIFEST.json` (`True`).
- **Source traceability:** `77 / 77` events traced to exact PDF filename and page number in `docs/PHASE_11_4_3_1_2023_SOURCE_TRACEABILITY.csv` (`0` unresolved).

---

## 3. Anomaly Investigations

### A. `TATACOFFEE` (`INE493A01027`) Demerger Footnote
- **Source notice:** `ind_prs17022023_1.pdf`, p. 2, exclusion #18: `Tata Coffee Ltd.* TATACOFFEE` — `* On account of proposed scheme of arrangement for demerger`.
- **Trading reality in 2023:** `TATACOFFEE` continued trading normally in `EQ` across all 5 sampled 2023 bhavcopies (`2023-03-29`: ₹201.90, `2023-03-31`: ₹205.85, `2023-09-06`: ₹259.10, `2023-09-28`: ₹256.60, `2023-09-29`: ₹257.05).
- **Separate corporate action timeline (verified from official public sources):**
  - Composite scheme of demerger (plantation business → TBFL) and amalgamation (remaining business → `TCPL`) became NCLT-effective **January 1, 2024**.
  - Record Date: **January 15, 2024**.
  - NSE Circular `NSE/CML/60172` (Jan 9, 2024) suspended trading in `TATACOFFEE` w.e.f. **January 15, 2024**.
  - Share allotment: `1` TCPL share per `22` TATACOFFEE (demerger) + `14` TCPL shares per `55` TATACOFFEE (amalgamation) — aggregate `3` TCPL shares per `10` TATACOFFEE shares (allotted Jan 19, 2024).
- **Governance conclusion:** Index removal (`2023-03-31`) must **remain separate** from corporate-action dissolution (`2024-01-01` / `2024-01-15`). Do not invent a successor `ISIN` or merge corporate action into the index-removal event. Logged as `ANOM_2023_01` / `DEF_11_4_3_1_02` (`MEDIUM`).

### B. `JIOFIN` (`INE758E01017`) Ad-Hoc Exclusion
- **Source notice:** `ind_prs05092023.pdf`, p. 1 (pub `2023-09-05`, close `2023-09-06`, effective `2023-09-07`).
- **Exact context:** Demerged from `RELIANCE`; notice states NSE Indices previously announced inclusion w.e.f. `2023-07-20` (press release `2023-07-17`) and listing occurred on `2023-08-21`. Because `JIOFIN` did not hit price bands on `2023-09-04` and `2023-09-05`, it was excluded from Nifty 500 (and 18 other indices) w.e.f. `2023-09-07` (*"if JIOFIN hits the price band on September 6, 2023, the exclusion shall not be deferred further"*).
- **Bhavcopy verification:** `2023-09-06` `EQ` `INE758E01017` (`225,413,157` shares, ₹56,848,829,290.55 turnover).
- **Chronology vs. Sep semi-annual review:** Independent ad-hoc event occurring 22 days before the `2023-09-29` semi-annual review (`ind_prs17082023.pdf`); the semi-annual notice does **not** supersede it.
- **Documented gap:** The referenced July 17, 2023 demerger **inclusion** PDF is not yet archived locally. Logged as `ANOM_2023_02` / `DEF_11_4_3_1_01` (`MEDIUM`).

### C. Intra-2023 Reversing Symbols (8 Normal Semi-Annual Churn Cases)
- Excluded Mar 2023 → Added Sep 2023: `ALOKINDS` (`INE270A01029`), `PGHL` (`INE199A01012`), `SFL` (`INE916U01025`), `SYMPHONY` (`INE225D01027`).
- Added Mar 2023 → Excluded Sep 2023: `JINDWORLD` (`INE247D01039`), `KENNAMET` (`INE717A01029`), `RUSTOMJEE` (`INE263M01029`), `TMB` (`INE668A01016`).
- Every `ISIN` was 100% consistent across both appearances.

---

## 4. Legacy 13-Column Bhavcopy Schema Audit

Full metrics in `docs/PHASE_11_4_3_1_2023_BHAVCOPY_SCHEMA_AUDIT.csv`:
- All 5 files have **`14` raw header slots** (`13` named columns + `1` trailing empty header `,`).
- **Zero** nulls/blanks, **zero** duplicate `(ISIN, series)` keys, **zero** invalid OHLC rows, **zero** non-positive prices, **zero** negative volumes/turnover, **zero** whitespace issues, **zero** multi-ISIN/multi-symbol collisions in equity series (`EQ`, `BE`, `BZ`, `SM`, `ST`).
- All `77` 2023 events resolved cleanly in `EQ` with zero alternate series sharing those symbols on the 5 sampled dates. *(Caveat: we only audited these 5 sessions; we do not claim no 2023 constituent ever traded in `BE` on other dates.)*
- Legacy-to-CM-UDiFF canonical mapping remains **`COMPATIBLE_WITH_EXPLICIT_MAPPER`** (consistent with `PHASE_11_4_2_1_SCHEMA_COMPATIBILITY_REPORT.md`).

---

## 5. Readiness for 2022 Acquisition

- **Ready to proceed to 2022 acquisition upon explicit user approval.**
- Do **not** start 2022 acquisition or Phase 11.5 automatically.
