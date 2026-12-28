# PHASE 11 — B07 (2026) 54-EVENT ROW-LEVEL MEMBERSHIP CONTENT VERIFICATION

**Date:** `2026-12-28`  
**Mode:** **STRICT READ-ONLY** *(zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, zero helper scripts created)*  
**Batch:** **`B07`** — **`54`** unique events (`27` `ADDITION`, `27` `REMOVAL`), effective **`2026-09-30`** (close of `2026-09-29`)  
**Review Status:** All **`54 / 54`** events remain **`PENDING_HUMAN_REVIEW`**

---

## 1. Executive Summary

All **`54`** unique `B07` events listed in `docs/PHASE_11_REMAINING_P1_313_DOCUMENT_INVENTORY.md` were verified row-by-row against the official NSE Indices press release `NSEI_PR_20260810_N500__ind_prs10082026.pdf` (pages `2–3`, section `2) Nifty 500`).

- **PDF content verification:** **`54 / 54`** exact matches (`27` `ADDITION`, `27` `REMOVAL`).
- **Independent ISIN identity verification:** The PDF does **not** print ISINs; all **`54 / 54`** ISINs matched uniquely in both official NSE `UDIFF` bhavcopies (`2026-09-29` and `2026-09-30`), including **`2` `BE`-series additions** (`MTARTECH`, `STLTECH`) and **`3` `RR`-series REIT additions** (`BAGMANE`, `BIRET`, `EMBASSY`).
- **Classification totals:** **`V1 = 54`**, **`V2 = 0`**, **`V3 = 0`**, **`V4 = 0`**, **`V5 = 0`**.

---

## 2. Exact Batch Scope

- `54` unique event IDs (`27` `ADDITION` + `27` `REMOVAL`), effective `2026-09-30`.
- `0` `B01–B06`, `0` `2025`, and `0` `P0` events included.

---

## 3. PDF Identity & SHA-256

| Field | Value |
| :--- | :--- |
| **Manifest Source ID** | `NSEI_PR_20260810_N500` |
| **Archived PDF Path** | `data/raw/nifty_indices/evidence_archive/NSEI_PR_20260810_N500__ind_prs10082026.pdf` |
| **File Size** | `983,307` bytes |
| **Total Pages** | `46` (Nifty 500 section spans **Pages `2–3`**) |
| **Disk SHA-256** | `56a3d162e4aabd8767686010afb01eb8dd21dc089d5cf8995a8a34091eef9bff` |
| **Manifest SHA-256** | `56a3d162e4aabd8767686010afb01eb8dd21dc089d5cf8995a8a34091eef9bff` (**MATCH**) |
| **Manifest File** | `data/manifests/phase_11_3_4_evidence_pilot.json` |
| **Issuing Authority (p.1)** | Index Maintenance Sub-Committee (Equity), NSE Indices Limited |
| **Title (p.1)** | `PRESS RELEASE` — `Replacements in indices` |

---

## 4. Publication & Effective Dates

- **Publication date (p.1):** `Mumbai, August 10, 2026` (`2026-08-10`).
- **Effective date text (p.1):** `"These changes shall become effective from September 30, 2026 (close of September 29, 2026)."`

---

## 5. Individual Event Verification Table (`54 / 54`)

| event_id | Symbol | Company Name (PDF) | Event Type | Effective Date | PDF Page | PDF Row | ISIN (External — Not in PDF) | Bhavcopy Identity (`2026-09-29` / `2026-09-30`) | Ann. Date (DB / PDF) | Class. | Notes |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `uev_f52c0a01c4` | `AETHER` | Aether Industries Ltd. | ADDITION | `2026-09-30` | p.2 | Sr. 1 | `INE0BWX01014` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_c45e80a490` | `AVANTIFEED` | Avanti Feeds Ltd. | ADDITION | `2026-09-30` | p.2 | Sr. 2 | `INE871C01038` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_c646923de6` | `AZAD` | Azad Engineering Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 3 | `INE02IJ01035` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_3dfcee27d0` | `BAGMANE` | Bagmane Prime Office REIT | ADDITION | `2026-09-30` | p.3 | Sr. 4 | `INE2OVN25015` | `RR` / `RR` MATCH | BLANK / `2026-08-10` | **V1** | Exact PDF match; REIT (`RR`/`RR`) |
| `uev_e0ed494d0c` | `BHARATCOAL` | Bharat Coking Coal Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 5 | `INE05XR01022` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_d63e3461df` | `BBOX` | Black Box Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 6 | `INE676A01027` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_62ce6f4d4b` | `BIRET` | Brookfield India Real Estate Trust | ADDITION | `2026-09-30` | p.3 | Sr. 7 | `INE0FDU25010` | `RR` / `RR` MATCH | BLANK / `2026-08-10` | **V1** | Exact PDF match; REIT (`RR`/`RR`) |
| `uev_789144e71e` | `CMPDI` | Central Mine Planning & Design Institute Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 8 | `INE05HV01027` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_2a95eec41c` | `CLEANMAX` | Clean Max Enviro Energy Solutions Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 9 | `INE647U01026` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_7186a0ce92` | `CUPID` | Cupid Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 10 | `INE509F01029` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_4437fe2f38` | `EMBASSY` | Embassy Office Parks REIT | ADDITION | `2026-09-30` | p.3 | Sr. 11 | `INE041025011` | `RR` / `RR` MATCH | BLANK / `2026-08-10` | **V1** | Exact PDF match; REIT (`RR`/`RR`) |
| `uev_ab6b16bd37` | `FRACTAL` | Fractal Analytics Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 12 | `INE212S01015` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_0efefdc72e` | `INOXINDIA` | INOX India Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 13 | `INE616N01034` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_0a03c06d11` | `KIRLOSBROS` | Kirloskar Brothers Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 14 | `INE732A01036` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_1d207688c9` | `KSB` | KSB Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 15 | `INE999A01023` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_9772668b4b` | `MTARTECH` | MTAR Technologies Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 16 | `INE864I01014` | `BE` / `BE` MATCH | BLANK / `2026-08-10` | **V1** | Exact PDF match; non-EQ series (BE/BE) |
| `uev_0dbfe9c6cf` | `PRIVISCL` | Privi Speciality Chemicals Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 17 | `INE959A01019` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_2f671e6751` | `RUBICON` | Rubicon Research Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 18 | `INE506V01022` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_4f203225fe` | `SANSERA` | Sansera Engineering Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 19 | `INE953O01021` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_4517ca7c35` | `SHRIPISTON` | SPR Auto Technologies Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 20 | `INE526E01018` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_2acc15bd11` | `STLTECH` | Sterlite Technologies Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 21 | `INE089C01029` | `BE` / `BE` MATCH | BLANK / `2026-08-10` | **V1** | Exact PDF match; non-EQ series (BE/BE) |
| `uev_c55a4d29f3` | `TDPOWERSYS` | TD Power Systems Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 22 | `INE419M01035` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_68b45d0468` | `THANGAMAYL` | Thangamayil Jewellery Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 23 | `INE085J01014` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_5bd98cee39` | `VAML` | Vedanta Aluminium Metal Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 24 | `INE1CDF01017` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_387784dd18` | `VISL` | Vedanta Iron and Steel Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 25 | `INE1CLE01013` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_d6a304bea8` | `VOGL` | Vedanta Oil and Gas Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 26 | `INE704J01044` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_f80994ae37` | `VEDPOWER` | Vedanta Power Ltd. | ADDITION | `2026-09-30` | p.3 | Sr. 27 | `INE694L01019` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_83f05b8250` | `3MINDIA` | 3M India Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 1 | `INE470A01017` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_8fb5267a03` | `ABFRL` | Aditya Birla Fashion and Retail Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 2 | `INE647O01011` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_fe96c90d99` | `ABLBL` | Aditya Birla Lifestyle Brands Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 3 | `INE14LE01019` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_3e1eeb223a` | `BAYERCROP` | Bayer Cropscience Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 4 | `INE462A01022` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_35fb07b2fc` | `BIKAJI` | Bikaji Foods International Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 5 | `INE00E101023` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_bef604a6e4` | `BLUEDART` | Blue Dart Express Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 6 | `INE233B01017` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_9d12f3488c` | `BLUEJET` | Blue Jet Healthcare Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 7 | `INE0KBH01020` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_e6feae0aa8` | `BBTC` | Bombay Burmah Trading Corporation Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 8 | `INE050A01025` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_9019c8a4fe` | `MAPMYINDIA` | C.E. Info Systems Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 9 | `INE0BV301023` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_9343d1925f` | `CHALET` | Chalet Hotels Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 10 | `INE427F01016` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_8667913a5a` | `DCMSHRIRAM` | DCM Shriram Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 11 | `INE499A01024` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_e55b244d6b` | `ERIS` | Eris Lifesciences Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 12 | `INE406M01024` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_bbab108bd3` | `GODIGIT` | Go Digit General Insurance Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 13 | `INE03JT01014` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_09a4d5677c` | `INDGN` | Indegene Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 14 | `INE065X01017` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_15f9cbe7fc` | `JSWDULUX` | JSW Dulux Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 15 | `INE133A01011` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_73a95814d1` | `JUBLPHARMA` | Jubilant Pharmova Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 16 | `INE700A01033` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_36bfb24a8c` | `LATENTVIEW` | Latent View Analytics Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 17 | `INE0I7C01011` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_8f5f066c8b` | `THELEELA` | Leela Palaces Hotels & Resorts Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 18 | `INE0AQ201015` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_47abb5c6f8` | `NEWGEN` | Newgen Software Technologies Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 19 | `INE619B01017` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_09fa720e8e` | `NIVABUPA` | Niva Bupa Health Insurance Company Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 20 | `INE995S01015` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_bf340f873c` | `PFIZER` | Pfizer Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 21 | `INE182A01018` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_8da4aafd12` | `SAPPHIRE` | Sapphire Foods India Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 22 | `INE806T01020` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_390eefa8b5` | `SAREGAMA` | Saregama India Ltd | REMOVAL | `2026-09-30` | p.2 | Sr. 23 | `INE979A01025` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_1550c2d812` | `SBFC` | SBFC Finance Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 24 | `INE423Y01016` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_98cd81b29e` | `SONATSOFTW` | Sonata Software Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 25 | `INE269A01021` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_c980214a76` | `SPLPETRO` | Supreme Petrochem Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 26 | `INE663A01033` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |
| `uev_e919276c4a` | `TRAVELFOOD` | Travel Food Services Ltd. | REMOVAL | `2026-09-30` | p.2 | Sr. 27 | `INE103V01028` | `EQ` / `EQ` MATCH | BLANK / `2026-08-10` | **V1** | Exact match |

---

## 6. Exact Page & Row References

- **Exclusions (`REMOVAL`, 27 rows):** **Page 2**, Sr. No. `1–27`.
- **Inclusions (`ADDITION`, 27 rows):** **Page 2** Sr. No. `1–2`; **Page 3** Sr. No. `3–27`.

---

## 7. ISIN Identity Evidence & Limitations

`NSEI_PR_20260810_N500__ind_prs10082026.pdf` does **not** print ISINs. Identity was corroborated independently using official NSE `UDIFF` bhavcopies:
- Pre-effective: `data/raw/nse/identity_evidence/BhavCopy_NSE_CM_0_0_0_20260929_F_0000.csv.zip` (`SHA-256: a30fa5330e5434937fa583473b3ee89d7678bce9209177fa29805c66c33369a7`)
- Effective: `data/raw/nse/identity_evidence/BhavCopy_NSE_CM_0_0_0_20260930_F_0000.csv.zip` (`SHA-256: 0ece4833d287f504885258a40edc21fd6368632849b87add88d288f1ef0d4a59`)
- Result: **`54 / 54`** matches (`49` `EQ`/`EQ` + `2` `BE`/`BE` `MTARTECH`, `STLTECH` + `3` `RR`/`RR` REITs `BAGMANE`, `BIRET`, `EMBASSY`; `0` missing or mismatched).

---

## 8. Announcement-Date Findings

- Inventory/DB `announcement_date` field: **`MISSING` (blank)** for all `54 / 54` events.
- Documentary PDF publication date (p.1): **`2026-08-10`**.
- **No database write was performed.**

---

## 9. Footnotes, Corrections & Superseding Documents

- Page 3 applicability note: `"The above replacements will also be applicable to Nifty500 Equal Weight, Nifty500 Multicap 50:25:25 and Nifty500 LargeMidSmall Equal-Cap Weighted indices."`
- No revocations or superseding notices archived for this cycle.

---

## 10. V1–V5 Classification Counts

| Classification | Count |
| :--- | ---: |
| `V1` — `CONTENT_SUPPORTS_EVENT` | **54** |
| `V2` — `CONTENT_CONTRADICTS_EVENT` | **0** |
| `V3` — `INSUFFICIENT_EVIDENCE` | **0** |
| `V4` — `CONFLICTING_PRIMARY_DOCUMENTS` | **0** |
| `V5` — `IDENTITY_MAPPING_UNVERIFIED` | **0** |
| **Total** | **54** |

---

## 11. Exceptions & Notable Observations

No `V2–V5` exceptions. Reviewer awareness notes:
1. `uev_3dfcee27d0` (`BAGMANE`), `uev_62ce6f4d4b` (`BIRET`), `uev_4437fe2f38` (`EMBASSY`): Real Estate Investment Trusts (REITs) trading in **`RR` series** on both `2026-09-29` and `2026-09-30` (identity verified).
2. `uev_9772668b4b` (`MTARTECH`), `uev_2acc15bd11` (`STLTECH`): **`BE` series** on both `2026-09-29` and `2026-09-30` (identity verified).
3. `uev_e55b244d6b` (`ERIS`): Previously flagged `REMOVAL → REMOVAL` sequence in the deep audit remains for human-reviewer context; does not contradict this PDF row.

---

## 12. Human-Review Status Confirmation

All **`54 / 54`** events remain **`PENDING_HUMAN_REVIEW`**.

---

## 13. Explicit Read-Only Safety Statement

Zero code edits, zero DB writes, zero approvals/rejections, zero AI updates, zero downloads, and zero helper scripts were created or executed.
