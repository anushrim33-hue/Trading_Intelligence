# Phase 11.2 — Security Master & Identity Reconciliation Audit

**Date:** 2026-12-28  
**Input Dataset:** 20-session NSE CM-UDiFF pilot (`2026-11-27` → `2026-12-24`, `56,009` clean `EQ` rows, `2,882` unique ISINs).  
**Primary Identifier Policy:** `ISIN` is the canonical primary security key. Different ISINs sharing a ticker symbol are **never** merged.

---

## 1. Implementation Added
- **`backend/app/shared/security_master/identity.py`** (coexists cleanly alongside existing `universe.py`; zero cross-track imports):
  - `IdentityMappingRecord` — dated half-open `[effective_from, effective_to)` mapping with explicit `resolution_status`.
  - `SecurityIdentityRegistry` — enforces uniqueness and non-overlapping validity intervals per ISIN and per symbol; supports point-in-time `lookup_symbol_by_isin` and `lookup_isin_by_symbol`.
  - `detect_identifier_anomalies` — detects same-ISIN ticker changes and multi-ISIN symbol transitions.
  - `build_identity_history` — builds non-overlapping historical mappings from bhavcopy frames.
  - `classify_missing_observations` — neutrally classifies partial windows (`FIRST_APPEARED_AFTER_START`, `ABSENT_AT_WINDOW_END`, `INTERMITTENT_GAP`, `PARTIAL_INTERNAL_WINDOW_UNVERIFIED`) without assuming errors or inventing delistings.

---

## 2. Five Multi-Symbol ISINs (Confirmed Ticker Changes — Same ISIN, 20/20 Sessions)

| ISIN | Earlier Symbol & Name | Effective Range | Later Symbol & Name | Effective Range | Status |
|---|---|---|---|---|---|
| `INE288A01013` | `MAHSCOOTER` (MAHARASHTRA SCOOTERS LTD) | `2026-11-27` → `2026-12-07` (`7d`) | `BAJAJNIV` (BAJAJ NIVESH LIMITED) | `2026-12-08` → `2026-12-24` (`13d`) | `CONFIRMED_TICKER_CHANGE_SAME_ISIN` |
| `INE294G01026` | `ROML` (RAJ OIL MILLS LIMITED) | `2026-11-27` → `2026-12-04` (`6d`) | `RAJCC` (RAJ CONSUMER CARE LIMITED) | `2026-12-07` → `2026-12-24` (`14d`) | `CONFIRMED_TICKER_CHANGE_SAME_ISIN` |
| `INE586B01026` | `TAJGVK` (TAJ GVK HOTELS & RESORTS) | `2026-11-27` → `2026-12-16` (`14d`) | `KRISHNAGVK` (KRISHNA GVK LUXURY HOTELS) | `2026-12-17` → `2026-12-24` (`6d`) | `CONFIRMED_TICKER_CHANGE_SAME_ISIN` |
| `INF247L01023` | `MOM100` (MOTILAL OS MIDCAP100 ETF) | `2026-11-27` → `2026-12-15` (`13d`) | `MOMID100` (MOTILAL OS MIDCAP100 ETF) | `2026-12-16` → `2026-12-24` (`7d`) | `CONFIRMED_TICKER_CHANGE_SAME_ISIN` |
| `INF247L01536` | `MOM50` (MOTILAL OSWAL M50 ETF) | `2026-11-27` → `2026-12-15` (`13d`) | `MONIFTY` (MOTILAL OSWAL M50 ETF) | `2026-12-16` → `2026-12-24` (`7d`) | `CONFIRMED_TICKER_CHANGE_SAME_ISIN` |

---

## 3. Four Multi-ISIN Ticker Symbols (Unresolved Pending Official Corporate-Action Records)

| Symbol | Old ISIN & Last Close | New ISIN & First Close (bhavcopy `PrvsClsgPric`) | Observed Dates | Status |
|---|---|---|---|---|
| `BOSCHLTD` | `INE323A01026` (`54,735.00` on `2026-12-22`) | `INE323A01034` (`3,270.00` on `2026-12-23`, prev `54,735.00`) | `18d` + `2d` | `UNRESOLVED_ISIN_CHANGE` |
| `INTERARCH` | `INE00M901018` (`1,526.50` on `2026-11-27`) | `INE00M901026` (`305.60` on `2026-11-30`, prev `1,526.50`) | `1d` + `19d` | `UNRESOLVED_ISIN_CHANGE` |
| `KAPSTON` | `INE542Z01028` (`691.90` on `2026-12-09`) | `INE542Z01036` (`152.15` on `2026-12-10`, prev `691.90`; absent after `2026-12-11`) | `9d` + `2d` | `UNRESOLVED_ISIN_CHANGE` |
| `SPAL` | `INE212I01016` (`984.00` on `2026-12-09`) | `INE212I01024` (`214.05` on `2026-12-10`, prev `984.00`) | `9d` + `11d` | `UNRESOLVED_ISIN_CHANGE` |

*(No corporate-action type or split ratio is invented here. Official NSE corporate-action circulars are required to confirm exact adjustment factors before stitching prices across ISIN transitions.)*

---

## 4. Missing-Observation Breakdown & Discrepancy Reconciliation

### Why Phase 11.1 vs Phase 11.2 Counts Differed
- **Phase 11.1** evaluated **non-mutually-exclusive** boolean flags:
  - `first_date > 2026-11-27`: `99`
  - `last_date < 2026-12-24`: `68`
  - `first_date == 2026-11-27 & last_date == 2026-12-24 & sessions < 20`: `27`
  - Sum = `99 + 68 + 27 = 194` (**5 ISINs were double-counted** because they both appeared after `2026-11-27` AND exited before `2026-12-24`).
- **Phase 11.2** (`classify_missing_observations`) uses **mutually exclusive** buckets summing to the exact `189` unique partial ISINs (`2,882 - 2,693 = 189`):
  - `FIRST_APPEARED_AFTER_START`: **`94`** (`99 - 5`)
  - `ABSENT_AT_WINDOW_END`: **`63`** (`68 - 5`)
  - `INTERMITTENT_GAP`: **`27`**
  - `PARTIAL_INTERNAL_WINDOW_UNVERIFIED`: **`5`**
  - Sum = `94 + 63 + 27 + 5 = 189`.

### Exact 5 Overlapping Partial-Window ISINs
| ISIN | Symbol | Name | Observed Range | Sessions |
|---|---|---|---|---|
| `INE304D01012` | `SAMBANDAM` | SAMBANDAM SPINNING MILL L | `2026-11-30` → `2026-12-18` | `15` |
| `INE542Z01036` | `KAPSTON` | KAPSTON SERVICES LIMITED | `2026-12-10` → `2026-12-11` | `2` |
| `INE657B01025` | `BLUECHIP` | BLUE CHIP INDIA LIMITED | `2026-12-14` → `2026-12-15` | `2` |
| `INE731U01028` | `DIGJAMLMTD` | DIGJAM LTD | `2026-12-14` → `2026-12-22` | `7` |
| `INE933B01012` | `SIGMAADV` | SIGMA ADVANCED SYSTEM LTD | `2026-11-30` → `2026-12-10` | `9` |

---

## 5. Reconciliation Evidence & Full Test Results
- **Deterministic reproducibility:** `build_identity_history()` executed twice on the raw 20-session pilot → exact match (`REPRODUCIBLE_2887: True`, `2,887` records).
- **All 5 same-ISIN ticker transitions verified:** `OK=True` on every boundary date lookup (`MAHSCOOTER→BAJAJNIV`, `ROML→RAJCC`, `TAJGVK→KRISHNAGVK`, `MOM100→MOMID100`, `MOM50→MONIFTY`).
- **All 4 multi-ISIN symbols verified separate:** `BOSCHLTD`, `INTERARCH`, `KAPSTON`, `SPAL` (`count=2`, `status='UNRESOLVED_ISIN_CHANGE'` for every record).
- **Complete backend pytest suite (`python -m pytest -v`):** **`149 passed, 1 skipped, 49 warnings in 20.70s`** (architecture isolation tests passed; the 1 skipped test is `test_live_postgresql_round_trip` because `TEST_POSTGRES_URL` is unset in this run).

---

## 6. Rules Preserved & Remaining Limitations
- Original raw data files untouched.
- No corporate action, merger, split, delisting, or security relationship invented.
- No models trained, no factor performance calculated, and no broker connected.
- Remaining limitations: official corporate-action records needed to resolve the 4 multi-ISIN cases; historical Nifty 500 constituent archive and multi-year history remain unavailable.
- **STOP:** Phase 11.2 reconciliation complete; Phase 11.3 NOT started.
