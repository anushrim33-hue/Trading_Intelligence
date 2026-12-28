# Phase 11.1 — First Real Data Ingestion Validation Report

**Date:** 2026-12-28  
**Scope:** One-day ingestion pilot only (`2026-12-24`). **Does NOT establish statistical backtest readiness and does NOT mark the full dataset as `VERIFIED`.**

---

## 1. Original Files Inspected (Preserved Unmodified)

| File | Location Note | Size (bytes) | SHA-256 |
|---|---|---|---|
| `data/raw/NSE.zip` | Located directly in `data/raw/` (not `data/raw/nse/`); contains `BhavCopy_NSE_CM_0_0_0_20261224_F_0000.csv` | `208338` | `cb5b55f2e820c7fe443af3c3f79848646e390c0313200d2c43e648cb04d8ee52` |
| `data/raw/Nifty 500 TRI.csv` | Located directly in `data/raw/` (not `data/raw/nifty_indices/`) | `114` | `a00a59788ff0cc494305e2be82e5412053bbd108b179da189a4a3fc15902e05b` |

Both original files were inspected strictly read-only and remain unmodified.

---

## 2. Validation Results Matrix

| Check | Status | Actual Evidence |
|---|---|---|
| Both original files readable | **PASS** | `NSE.zip` extracted cleanly in memory; `Nifty 500 TRI.csv` parsed cleanly (`utf-8-sig`) |
| Trading dates match | **PASS** | NSE `TradDt = ['2026-12-24']` matches TRI `Date = '24 Dec 2026'` (`2026-12-24`) |
| NSE required columns present (`TradDt, ISIN, TckrSymb, SctySrs, OpnPric, HghPric, LwPric, ClsPric, TtlTradgVol`) | **PASS** | All 9 required columns present (`34` total columns); missing = `[]` |
| TRI required columns present (`IndexName, Date, Total Returns Index, Net Total Return Index`) | **PASS** | All 4 required columns present |
| Valid `EQ`-series record count | **PASS** | `2,814` valid clean `EQ` rows out of `3,747` total bhavcopy rows |
| NSE missing values in required columns (`EQ`) | **PASS** | `0` missing across all 9 required columns |
| NSE duplicate records (`EQ`) | **PASS** | `0` duplicates on `(TradDt, TckrSymb, SctySrs)`; `0` duplicates on `(TradDt, ISIN)` |
| NSE price validity (`EQ`) | **PASS** | `0` non-positive prices (`<= 0`); `0` invalid OHLC relationships |
| NSE volume validity (`EQ`) | **PASS** | `0` negative volumes (`< 0`); `0` zero volumes (`== 0`) |
| TRI values valid & non-missing | **PASS** | `NIFTY 500`: `Total Returns Index = 38102.76`, `Net Total Return Index = 34970.34`, `0` missing, `0` duplicates |
| SHA-256 checksums computed & manifest registered | **PASS** | Registered in `data/manifests/pilot_20261224_manifest.json` and `docs/PHASE_11_1_DATA_MANIFEST.md` |
| Expected directory placement (`nse/` & `nifty_indices/`) | **FAIL** *(minor, non-destructive)* | Files were placed directly in `data/raw/` rather than subdirectories; left in place to preserve original files |
| Multi-day continuity & missing-session check | **NOT_VERIFIABLE** | Only 1 trading session (`2026-12-24`) supplied |
| Historical Nifty 500 constituent membership & survivorship | **NOT_VERIFIABLE** | No historical constituent file supplied |
| Corporate actions & price adjustment consistency | **NOT_VERIFIABLE** | No corporate-action file supplied |
| Point-in-time `available_at` external verification | **NOT_VERIFIABLE** | Single EOD archive contains session date (`2026-12-24`), not publication timestamp |

---

## 3. Sample Verified `EQ`-Series Records (`2026-12-24`)

| TradDt | ISIN | TckrSymb | SctySrs | OpnPric | HghPric | LwPric | ClsPric | TtlTradgVol |
|---|---|---|---|---|---|---|---|---|
| `2026-12-24` | `INE144J01027` | `20MICRONS` | `EQ` | `169.98` | `170.50` | `165.68` | `167.17` | `24684` |
| `2026-12-24` | `INE466L01038` | `360ONE` | `EQ` | `1262.00` | `1263.90` | `1233.30` | `1233.70` | `517379` |
| `2026-12-24` | `INF579M01BB5` | `GOLD360` | `EQ` | `121.60` | `122.40` | `121.25` | `122.20` | `4679` |
| `2026-12-24` | `INF579M01BP5` | `MSCI360` | `EQ` | `10.60` | `10.60` | `10.29` | `10.37` | `136` |
| `2026-12-24` | `INF579M01BC3` | `SILVER360` | `EQ` | `142.50` | `144.99` | `142.50` | `144.57` | `11188` |

---

## 4. Explicit Limitations
- This is a **one-day ingestion pilot only** (`2026-12-24`).
- Full historical dataset is **NOT `VERIFIED`**, and statistical backtesting is **NOT ready**.
- No missing observations fabricated, no dates filled, no models trained, and no factor performance calculated.
