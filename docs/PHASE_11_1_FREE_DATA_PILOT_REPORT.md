# Phase 11.1 — Free Positional Data Pilot Report

**Date:** 2026-12-28  
**Budget:** INR 0  
**Track:** A — Positional Only  
**Overall Pilot Status:** **BLOCKED** (official portals require interactive browser download; automated scraping/anti-bot bypass is prohibited by project rules).

---

## 1. Data Workspace Created
Created preserving all raw-file immutability boundaries:
- `data/raw/nse/`
- `data/raw/nifty_indices/`
- `data/raw/corporate_actions/`
- `data/raw/macro/`
- `data/staging/`
- `data/processed/positional/`
- `data/manifests/`
- `data/validation/`
- `data/quarantine/`

---

## 2. Official Public Sources Evaluated
| Source | Official URL | Access Method | Automated Fetch Policy |
|---|---|---|---|
| NSE All Reports / Historical Equity Archives | `https://www.nseindia.com/all-reports` | Interactive manual download (CSV/ZIP) | **Prohibited** to scrape or bypass anti-bot/session checks |
| Nifty Indices Historical Data & TRI | `https://www.niftyindices.com/reports/historical-data` | Interactive manual CSV download | **Manual download required** (interactive form) |
| RBI Database on Indian Economy (DBIE) | `https://data.rbi.org.in` | Interactive download (Excel/CSV) | Manual download recommended |

---

## 3. Pilot Acquisition Status (5 NSE Securities × 20 Sessions + Nifty 500 TRI)

| Dataset | Status | Reason / Next Step |
|---|---|---|
| 5 NSE-listed securities daily OHLCV (20 sessions) | **BLOCKED** | No local CSV files present in `data/raw/nse/`. Download manually via NSE *All Reports* / *Security-wise Price Volume Archives*. |
| Nifty 500 TRI corresponding 20 sessions | **BLOCKED** | No local CSV files present in `data/raw/nifty_indices/`. Download manually via Nifty Indices *Historical Data* (select Total Returns Index). |
| Validation checks (duplicates, OHLC, gaps, alignment) | **MISSING** | Validation engine (`backend/app/shared/data/validation.py`) is ready and tested on synthetic fixtures; awaiting real downloaded CSVs in `data/raw/`. |

No synthetic or fabricated market prices were substituted.

---

## 4. Safe Manual Download Steps (To Unblock Pilot)
1. Download 20 consecutive trading sessions for 5 liquid NSE equities (e.g., `RELIANCE`, `TCS`, `INFY`, `HDFCBANK`, `ICICIBANK`) from `https://www.nseindia.com/all-reports` into `data/raw/nse/` (do not rename or alter originals).
2. Download the matching date range for **NIFTY 500 TRI** from `https://www.niftyindices.com/reports/historical-data` into `data/raw/nifty_indices/`.
3. Record original filenames, SHA-256 checksums, and download timestamps in `docs/PHASE_11_1_DATA_MANIFEST.md`.
4. Run ingestion + Phase 1 validation into `data/staging/` and `data/validation/` (never overwriting `data/raw/`).
