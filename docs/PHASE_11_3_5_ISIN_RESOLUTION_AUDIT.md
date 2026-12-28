# Phase 11.3.5 — Historical ISIN Resolution & Evidence Verification Audit

**Date:** 2026-12-28  
**Total Events Audited:** **`116`** (`62` w.e.f. `2026-03-30`, `54` w.e.f. `2026-09-30`)  
**Historically Verified ISIN Resolutions:** **`0 / 116`** (`0.0%`)  
**Quarantined (`MISSING_ISIN`):** **`116 / 116`** (NONE auto-approved; NONE allowed into `HistoricalUniverseRegistry`).

---

## 1. Authoritative Sources Required to Resolve ISINs
1. **Official NSE CM-UDiFF Common Bhavcopy Final (zip) on exact effective dates:**
   - `2026-03-27` / `2026-03-30` (for the 62 events in `NSEI_PR_20260223_N500`)
   - `2026-09-29` / `2026-09-30` (for the 54 events in `NSEI_PR_20260810_N500`)
2. **Official NSE corporate-action / symbol-change / ISIN-change circulars** (for transitions like `MAHSCOOTER → BAJAJNIV` and missing-symbol cases like `GUJGASLTD`).
3. **Strict rule:** The local Nov–Dec 2026 20-session pilot (`2026-11-27` → `2026-12-24`) is shown below **strictly as a non-proof candidate reference** — it does **NOT** prove which ISIN was valid on `2026-03-30` or `2026-09-30`.

---

## 2. `PENDING_REVIEW` vs. `MISSING_ISIN` Quarantine (Code-Verified)
In `backend/app/shared/security_master/evidence_ingestion.py`:
- Every extracted event defaults to `review_status = PENDING_REVIEW`.
- When `isin` is absent, `quarantine_reason = 'MISSING_ISIN: Quarantined; ISIN must not be guessed.'` is set and the event is appended to `_quarantine`.
- `review_event()` **explicitly rejects** promoting any event with `quarantine_reason is not None` to `VERIFIED` (raises `ValueError`).
- `build_verified_universe_registry()` includes **only** events where `review_status == VERIFIED` AND `isin is not None` AND `effective_date is not None`.
- **Result:** No quarantined record can enter `HistoricalUniverseRegistry`.

---

## 3. Summary Counts (vs. Non-Proof Local Nov–Dec 2026 Pilot)
- **Total events:** `116`
- **Single candidate ISIN in Nov–Dec 2026 pilot (NOT historical proof):** `115`
- **Zero match in Nov–Dec 2026 pilot:** `1` (**`GUJGASLTD`**, excluded w.e.f. `2026-03-30` — concrete proof why current lists fail historical resolution)
- **Historically verified ISINs:** **`0 / 116`**

---

## 4. Complete 116-Event Resolution Table

| Event ID | Company Name | Symbol | Change | Effective Date | Candidate ISIN *(NON-PROOF)* | Evidence Source | Resolution Status | Unresolved Reason |
|---|---|---|---|---|---|---|---|---|
| `uev_cbba0cfb07` | Akums Drugs and Pharmaceuticals Ltd. | `AKUMS` | REMOVAL | `2026-03-30` | `INE09XN01023` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_b8a0c32f65` | Alembic Pharmaceuticals Ltd. | `APLLTD` | REMOVAL | `2026-03-30` | `INE901L01018` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_9c3fd1fa07` | Alkyl Amines Chemicals Ltd. | `ALKYLAMINE` | REMOVAL | `2026-03-30` | `INE150B01039` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_d1647b469b` | Alok Industries Ltd. | `ALOKINDS` | REMOVAL | `2026-03-30` | `INE270A01029` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_4f7a45a607` | AstraZenca Pharma India Ltd. | `ASTRAZEN` | REMOVAL | `2026-03-30` | `INE203A01020` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_7938ba9e0e` | BASF India Ltd. | `BASF` | REMOVAL | `2026-03-30` | `INE373A01013` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_c757c79bbe` | Campus Activewear Ltd. | `CAMPUS` | REMOVAL | `2026-03-30` | `INE278Y01022` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_f29cdad710` | Century Plyboards | `CENTURYPLY` | REMOVAL | `2026-03-30` | `INE348B01021` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_f196a3201f` | Cera Sanitaryware Ltd | `CERA` | REMOVAL | `2026-03-30` | `INE739E01017` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_2b79cf1d74` | Dr. Agarwal's Health Care Ltd. | `AGARWALEYE` | REMOVAL | `2026-03-30` | `INE943P01029` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_b08004a6a3` | Finolex Industries Ltd. | `FINPIPE` | REMOVAL | `2026-03-30` | `INE183A01024` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_57a737aaf0` | Godrej Agrovet Ltd. | `GODREJAGRO` | REMOVAL | `2026-03-30` | `INE850D01014` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_9fcd1ced1c` | Gujarat Gas Ltd. | `GUJGASLTD` | REMOVAL | `2026-03-30` | NONE | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Symbol absent from Nov-Dec 2026 pilot; awaiting `2026-03-30` bhavcopy & exchange notices |
| `uev_c32ab8d600` | Happiest Minds Technologies Ltd. | `HAPPSTMNDS` | REMOVAL | `2026-03-30` | `INE419U01012` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_643a2bca43` | INOX India Ltd. | `INOXINDIA` | REMOVAL | `2026-03-30` | `INE616N01034` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_99d8dcf9e0` | Jyothy Labs Ltd. | `JYOTHYLAB` | REMOVAL | `2026-03-30` | `INE668F01031` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_420a9df2a0` | Kirloskar Brothers Ltd. | `KIRLOSBROS` | REMOVAL | `2026-03-30` | `INE732A01036` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_1d67473c71` | KSB Ltd. | `KSB` | REMOVAL | `2026-03-30` | `INE999A01023` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_d62b1a0efb` | Maharashtra Scooters Ltd. | `MAHSCOOTER` | REMOVAL | `2026-03-30` | `INE288A01013` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_e19a55b27f` | Maharashtra Seamless Ltd. | `MAHSEAMLES` | REMOVAL | `2026-03-30` | `INE271B01025` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_cb1e20d703` | Metropolis Healthcare Ltd. | `METROPOLIS` | REMOVAL | `2026-03-30` | `INE112L01020` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_391dfc0640` | Praj Industries Ltd. | `PRAJIND` | REMOVAL | `2026-03-30` | `INE074A01025` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_674fa3b11c` | Procter & Gamble Hygiene & Health Care Ltd. | `PGHH` | REMOVAL | `2026-03-30` | `INE179A01014` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_d4ee1072ea` | Rashtriya Chemicals & Fertilizers Ltd. | `RCF` | REMOVAL | `2026-03-30` | `INE027A01015` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_8c53cb7156` | Reliance Infrastructure Ltd. | `RELINFRA` | REMOVAL | `2026-03-30` | `INE036A01016` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_954dbf73c4` | Sundram Fasteners Ltd. | `SUNDRMFAST` | REMOVAL | `2026-03-30` | `INE387A01021` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_30a7335cfa` | Triveni Engineering & Industries Ltd. | `TRIVENI` | REMOVAL | `2026-03-30` | `INE256C01024` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_d7a7e75fdb` | Valor Estate Ltd. | `DBREALTY` | REMOVAL | `2026-03-30` | `INE879I01012` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_cd35f25df0` | Vedant Fashions Ltd. | `MANYAVAR` | REMOVAL | `2026-03-30` | `INE825V01034` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_067bf7b575` | Ventive Hospitality Ltd. | `VENTIVE` | REMOVAL | `2026-03-30` | `INE781S01027` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_cc5a32c17e` | V-Guard Industries Ltd. | `VGUARD` | REMOVAL | `2026-03-30` | `INE951I01027` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_6f648cd7ac` | Acutaas Chemicals Ltd. | `ACUTAAS` | ADDITION | `2026-03-30` | `INE00FF01025` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_353015b62c` | Aditya Infotech Ltd. | `CPPLUS` | ADDITION | `2026-03-30` | `INE819V01029` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_8f289d3e0a` | Allied Blenders and Distillers Ltd. | `ABDL` | ADDITION | `2026-03-30` | `INE552Z01027` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_b460172730` | Anthem Biosciences Ltd. | `ANTHEM` | ADDITION | `2026-03-30` | `INE0CZ201020` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_0a96db1cc2` | Anupam Rasayan India Ltd. | `ANURAS` | ADDITION | `2026-03-30` | `INE930P01018` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_a235962746` | Belrise Industries Ltd. | `BELRISE` | ADDITION | `2026-03-30` | `INE894V01022` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_a745c6eaa1` | Billionbrains Garage Ventures Ltd. | `GROWW` | ADDITION | `2026-03-30` | `INE0HOQ01053` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_63156c7283` | Canara HSBC Life Insurance Company Ltd. | `CANHLIFE` | ADDITION | `2026-03-30` | `INE01TY01017` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_023af45945` | Cartrade Tech Ltd. | `CARTRADE` | ADDITION | `2026-03-30` | `INE290S01011` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_feb4cc5514` | Cemindia Projects Ltd. | `CEMPRO` | ADDITION | `2026-03-30` | `INE686A01026` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_d4031c7889` | Emmvee Photovoltaic Power Ltd. | `EMMVEE` | ADDITION | `2026-03-30` | `INE1C6T01020` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_13ccee04eb` | Gabriel India Ltd. | `GABRIEL` | ADDITION | `2026-03-30` | `INE524A01029` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_5201393386` | Gallantt Ispat Ltd. | `GALLANTT` | ADDITION | `2026-03-30` | `INE297H01019` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_421b469310` | HDB Financial Services Ltd. | `HDBFS` | ADDITION | `2026-03-30` | `INE756I01012` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_6c4acfb3e6` | ICICI Prudential Asset Management Company Ltd. | `ICICIAMC` | ADDITION | `2026-03-30` | `INE346A01027` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_a4418a5c7e` | Jain Resource Recycling Ltd. | `JAINREC` | ADDITION | `2026-03-30` | `INE0YD401026` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_3548a2bbf8` | Lenskart Solutions Ltd. | `LENSKART` | ADDITION | `2026-03-30` | `INE956O01016` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_c432b1213c` | LG Electronics India Ltd. | `LGEINDIA` | ADDITION | `2026-03-30` | `INE324D01010` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_ff010c9632` | Meesho Ltd. | `MEESHO` | ADDITION | `2026-03-30` | `INE0VDM01015` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_74481f5c3d` | Paradeep Phosphates Ltd. | `PARADEEP` | ADDITION | `2026-03-30` | `INE088F01024` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_af29bea0ee` | Physicswallah Ltd. | `PWL` | ADDITION | `2026-03-30` | `INE0LP301011` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_59203d08ff` | Pine Labs Ltd. | `PINELABS` | ADDITION | `2026-03-30` | `INE15B701018` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_dc35aa4877` | Piramal Finance Ltd. | `PIRAMALFIN` | ADDITION | `2026-03-30` | `INE202B01038` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_79edfe83d2` | Supreme Petrochem Ltd. | `SPLPETRO` | ADDITION | `2026-03-30` | `INE663A01033` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_9db1a54648` | Tata Capital Ltd. | `TATACAP` | ADDITION | `2026-03-30` | `INE976I01016` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_96d300fd14` | Tata Motors Ltd. | `TMCV` | ADDITION | `2026-03-30` | `INE1TAE01010` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_afe76312d6` | Tega Industries Ltd. | `TEGA` | ADDITION | `2026-03-30` | `INE011K01018` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_3dfbb8a779` | Tenneco Clean Air India Ltd. | `TENNIND` | ADDITION | `2026-03-30` | `INE19RI01016` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_2dc2ed1bcd` | Travel Food Services Ltd. | `TRAVELFOOD` | ADDITION | `2026-03-30` | `INE103V01028` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_f4c61ba7ed` | Urban Company Ltd. | `URBANCO` | ADDITION | `2026-03-30` | `INE0CAZ01013` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_62f07de6ed` | Zydus Wellness Ltd. | `ZYDUSWELL` | ADDITION | `2026-03-30` | `INE768C01028` | `NSEI_PR_20260223_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-03-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_83f05b8250` | 3M India Ltd. | `3MINDIA` | REMOVAL | `2026-09-30` | `INE470A01017` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_8fb5267a03` | Aditya Birla Fashion and Retail Ltd. | `ABFRL` | REMOVAL | `2026-09-30` | `INE647O01011` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_fe96c90d99` | Aditya Birla Lifestyle Brands Ltd. | `ABLBL` | REMOVAL | `2026-09-30` | `INE14LE01019` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_3e1eeb223a` | Bayer Cropscience Ltd. | `BAYERCROP` | REMOVAL | `2026-09-30` | `INE462A01022` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_35fb07b2fc` | Bikaji Foods International Ltd. | `BIKAJI` | REMOVAL | `2026-09-30` | `INE00E101023` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_bef604a6e4` | Blue Dart Express Ltd. | `BLUEDART` | REMOVAL | `2026-09-30` | `INE233B01017` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_9d12f3488c` | Blue Jet Healthcare Ltd. | `BLUEJET` | REMOVAL | `2026-09-30` | `INE0KBH01020` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_e6feae0aa8` | Bombay Burmah Trading Corporation Ltd. | `BBTC` | REMOVAL | `2026-09-30` | `INE050A01025` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_9019c8a4fe` | C.E. Info Systems Ltd. | `MAPMYINDIA` | REMOVAL | `2026-09-30` | `INE0BV301023` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_9343d1925f` | Chalet Hotels Ltd. | `CHALET` | REMOVAL | `2026-09-30` | `INE427F01016` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_8667913a5a` | DCM Shriram Ltd. | `DCMSHRIRAM` | REMOVAL | `2026-09-30` | `INE499A01024` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_e55b244d6b` | Eris Lifesciences Ltd. | `ERIS` | REMOVAL | `2026-09-30` | `INE406M01024` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_bbab108bd3` | Go Digit General Insurance Ltd. | `GODIGIT` | REMOVAL | `2026-09-30` | `INE03JT01014` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_09a4d5677c` | Indegene Ltd. | `INDGN` | REMOVAL | `2026-09-30` | `INE065X01017` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_15f9cbe7fc` | JSW Dulux Ltd. | `JSWDULUX` | REMOVAL | `2026-09-30` | `INE133A01029` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_73a95814d1` | Jubilant Pharmova Ltd. | `JUBLPHARMA` | REMOVAL | `2026-09-30` | `INE700A01033` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_36bfb24a8c` | Latent View Analytics Ltd. | `LATENTVIEW` | REMOVAL | `2026-09-30` | `INE0I7C01011` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_8f5f066c8b` | Leela Palaces Hotels & Resorts Ltd. | `THELEELA` | REMOVAL | `2026-09-30` | `INE0AQ201015` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_47abb5c6f8` | Newgen Software Technologies Ltd. | `NEWGEN` | REMOVAL | `2026-09-30` | `INE619B01017` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_09fa720e8e` | Niva Bupa Health Insurance Company Ltd. | `NIVABUPA` | REMOVAL | `2026-09-30` | `INE995S01015` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_bf340f873c` | Pfizer Ltd. | `PFIZER` | REMOVAL | `2026-09-30` | `INE182A01018` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_8da4aafd12` | Sapphire Foods India Ltd. | `SAPPHIRE` | REMOVAL | `2026-09-30` | `INE806T01020` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_390eefa8b5` | Saregama India Ltd | `SAREGAMA` | REMOVAL | `2026-09-30` | `INE979A01025` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_1550c2d812` | SBFC Finance Ltd. | `SBFC` | REMOVAL | `2026-09-30` | `INE423Y01016` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_98cd81b29e` | Sonata Software Ltd. | `SONATSOFTW` | REMOVAL | `2026-09-30` | `INE269A01021` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_c980214a76` | Supreme Petrochem Ltd. | `SPLPETRO` | REMOVAL | `2026-09-30` | `INE663A01033` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_e919276c4a` | Travel Food Services Ltd. | `TRAVELFOOD` | REMOVAL | `2026-09-30` | `INE103V01028` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_f52c0a01c4` | Aether Industries Ltd. | `AETHER` | ADDITION | `2026-09-30` | `INE0BWX01014` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_c45e80a490` | Avanti Feeds Ltd. | `AVANTIFEED` | ADDITION | `2026-09-30` | `INE871C01038` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_c646923de6` | Azad Engineering Ltd. | `AZAD` | ADDITION | `2026-09-30` | `INE02IJ01035` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_3dfcee27d0` | Bagmane Prime Office REIT | `BAGMANE` | ADDITION | `2026-09-30` | `INE2OVN25015` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_e0ed494d0c` | Bharat Coking Coal Ltd. | `BHARATCOAL` | ADDITION | `2026-09-30` | `INE05XR01022` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_d63e3461df` | Black Box Ltd. | `BBOX` | ADDITION | `2026-09-30` | `INE676A01027` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_62ce6f4d4b` | Brookfield India Real Estate Trust | `BIRET` | ADDITION | `2026-09-30` | `INE0FDU25010` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_789144e71e` | Central Mine Planning & Design Institute Ltd. | `CMPDI` | ADDITION | `2026-09-30` | `INE05HV01027` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_2a95eec41c` | Clean Max Enviro Energy Solutions Ltd. | `CLEANMAX` | ADDITION | `2026-09-30` | `INE647U01026` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_7186a0ce92` | Cupid Ltd. | `CUPID` | ADDITION | `2026-09-30` | `INE509F01029` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_4437fe2f38` | Embassy Office Parks REIT | `EMBASSY` | ADDITION | `2026-09-30` | `INE041025011` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_ab6b16bd37` | Fractal Analytics Ltd. | `FRACTAL` | ADDITION | `2026-09-30` | `INE212S01015` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_0efefdc72e` | INOX India Ltd. | `INOXINDIA` | ADDITION | `2026-09-30` | `INE616N01034` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_0a03c06d11` | Kirloskar Brothers Ltd. | `KIRLOSBROS` | ADDITION | `2026-09-30` | `INE732A01036` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_1d207688c9` | KSB Ltd. | `KSB` | ADDITION | `2026-09-30` | `INE999A01023` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_9772668b4b` | MTAR Technologies Ltd. | `MTARTECH` | ADDITION | `2026-09-30` | `INE864I01014` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_0dbfe9c6cf` | Privi Speciality Chemicals Ltd. | `PRIVISCL` | ADDITION | `2026-09-30` | `INE959A01019` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_2f671e6751` | Rubicon Research Ltd. | `RUBICON` | ADDITION | `2026-09-30` | `INE506V01022` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_4f203225fe` | Sansera Engineering Ltd. | `SANSERA` | ADDITION | `2026-09-30` | `INE953O01021` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_4517ca7c35` | SPR Auto Technologies Ltd. | `SHRIPISTON` | ADDITION | `2026-09-30` | `INE526E01018` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_2acc15bd11` | Sterlite Technologies Ltd. | `STLTECH` | ADDITION | `2026-09-30` | `INE089C01029` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_c55a4d29f3` | TD Power Systems Ltd. | `TDPOWERSYS` | ADDITION | `2026-09-30` | `INE419M01035` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_68b45d0468` | Thangamayil Jewellery Ltd. | `THANGAMAYL` | ADDITION | `2026-09-30` | `INE085J01014` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_5bd98cee39` | Vedanta Aluminium Metal Ltd. | `VAML` | ADDITION | `2026-09-30` | `INE1CDF01017` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_387784dd18` | Vedanta Iron and Steel Ltd. | `VISL` | ADDITION | `2026-09-30` | `INE1CLE01013` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_d6a304bea8` | Vedanta Oil and Gas Ltd. | `VOGL` | ADDITION | `2026-09-30` | `INE704J01044` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |
| `uev_f80994ae37` | Vedanta Power Ltd. | `VEDPOWER` | ADDITION | `2026-09-30` | `INE694L01019` | `NSEI_PR_20260810_N500` | **UNRESOLVED / QUARANTINED** | Awaiting official NSE bhavcopy for `2026-09-30` (Nov-Dec 2026 pilot is non-proof) |

---

## 5. Boundaries Preserved
- No invented ISINs, no guessed corporate actions, no current-list historical backfill.
- Original evidence PDFs and raw 20-session pilot files untouched.
- No models trained, no factor performance calculated, no broker connected.
