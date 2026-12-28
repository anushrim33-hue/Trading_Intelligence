# Phase 11.1 — Final 20-Session Pilot Dataset Audit Report

**Date:** 2026-12-28  
**Track:** A — Positional Only  
**Window Audited:** `2026-11-27` → `2026-12-24` (**20 trading sessions**, `56,009` clean `EQ`-series rows)  
**Original Data Modified:** **No** (strictly read-only audit).  
**Survivorship-Safe Historical Coverage Claimed:** **No** (20-session pilot only).

---

## 1. Audit Results Matrix

| # | Audit Area | Classification | Actual Evidence |
|---|---|---|---|
| 1 | All 20 NSE ZIP files & SHA-256 checksums | **PASS** | `20 / 20` exact byte-size & SHA-256 matches; `0` failures |
| 2 | All 20 NIFTY 500 TRI observations & checksum | **PASS** | `TRI_CHECKSUM_OK=True`, `20` rows, `0` missing, `0` duplicate dates |
| 3 | Exact trading-date alignment (NSE ↔ TRI) | **PASS** | `DATE_ALIGNMENT_EXACT=True` (`20` == `20`, `2026-11-27` → `2026-12-24`) |
| 4 | Stable identification using ISIN | **PASS** *(key finding)* | `2,882` unique ISINs vs `2,883` unique symbols; `0` duplicate `(TradDt, ISIN)` or `(TradDt, TckrSymb)` rows. Caught **5 ISINs with ticker changes** and **4 tickers with ISIN changes** inside just 20 sessions! |
| 5 | Security appearance & disappearance across sessions | **PASS** *(descriptive)* | `2,693` ISINs present 20/20 sessions; `189` partial (`99` appeared after day 1, `68` absent on day 20, `27` intermittent gaps) |
| 6 | Cause of missing observations (non-trading vs suspension vs delisting) | **NOT_VERIFIABLE** | Bhavcopy alone cannot separate zero-trade days, suspensions, series moves (`EQ`↔`BE`), ISIN changes, and delistings without exchange notices/corporate actions |
| 7 | Duplicate securities & identifier inconsistencies | **PASS** *(detected & logged)* | `0` duplicate keys; identifier transitions logged in Section 2 below |
| 8 | Corporate action adjustment availability | **NOT_VERIFIABLE** | No corporate-action dataset present in `data/raw/corporate_actions/` |
| 9 | Point-in-time `available_at` limitations | **NOT_VERIFIABLE** | EOD archives contain `TradDt` only, not exact external publication timestamps |
| 10 | Data manifest completeness | **PASS** *(minor path note)* | All 21 files checksummed & registered. Minor inconsistency: `nse_bhavcopies[].path` is relative to `data/` (`raw/nse/...`), while `nifty_500_tri.path` is relative to repo root (`data/raw/nifty_indices/...`). |

---

## 2. Real Identifier Changes Detected Inside the 20-Session Window

### 5 ISINs With Multiple Ticker Symbols
| ISIN | Observed Symbols |
|---|---|
| `INE288A01013` | `BAJAJNIV`, `MAHSCOOTER` |
| `INE294G01026` | `RAJCC`, `ROML` |
| `INE586B01026` | `KRISHNAGVK`, `TAJGVK` |
| `INF247L01023` | `MOM100`, `MOMID100` |
| `INF247L01536` | `MOM50`, `MONIFTY` |

### 4 Ticker Symbols With Multiple ISINs (e.g., corporate action / split / reclassification)
`BOSCHLTD`, `INTERARCH`, `KAPSTON`, `SPAL`

*(This confirms empirically why the security master must key on historical `(ISIN, symbol, effective_from, effective_to)` rather than ticker string alone.)*

---

## 3. Five Continuous Demonstration Securities (20 / 20 Sessions)

| Symbol | ISIN | Sessions | Close `2026-11-27` | Close `2026-12-24` |
|---|---|---|---|---|
| `RELIANCE` | `INE002A01018` | `20` | `1382.60` | `1228.80` |
| `TCS` | `INE467B01029` | `20` | `2572.50` | `2474.90` |
| `INFY` | `INE009A01021` | `20` | `1151.30` | `1083.50` |
| `HDFCBANK` | `INE040A01034` | `20` | `857.25` | `859.80` |
| `ICICIBANK` | `INE090A01021` | `20` | `1593.40` | `1630.00` |

*(Raw unadjusted close prices shown strictly for cross-sectional continuity verification — NOT factor calculations or performance claims.)*

---

## 4. Explicit Limitations
- No models trained, no factor performance calculated, and no missing observations fabricated or filled.
- Historical Nifty 500 membership, delisted securities, corporate actions, and multi-year depth remain unresolved.
- **STOP:** Phase 11.1 pilot audit complete; awaiting next explicit instruction.
