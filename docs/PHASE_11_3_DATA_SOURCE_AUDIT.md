# Phase 11.3 — Historical Nifty 500 Constituent Data Source Audit

**Date:** 2026-12-28  
**Track:** A — Positional Only  
**Rule:** Zero scraping of restricted sites, zero fabricated constituents, zero unverified assumptions about removed/delisted securities.

---

## 1. Authoritative Sources & Options

| Source / Option | Cost Tier | Provides Historical Constituents? | Includes Removed / Suspended / Delisted? | Format / Access | Key Limitations & Licensing |
|---|---|---|---|---|---|
| **NSE Indices Historical Index Reconstitution Press Releases / Circulars** | Free (public) | Partial (event-by-event) | Yes (additions & removals announced in circulars) | PDF / web notices | Not packaged as a single free 10-year machine-readable CSV; requires manual parsing & verification of every semi-annual and ad-hoc change. |
| **NSE Indices Current Nifty 500 Constituent List CSV** (`niftyindices.com`) | Free (public) | **No** (point-in-time snapshot only) | **No** | CSV download | **Severe survivorship bias if backfilled historically.** Usable *only* as `PARTIALLY_VERIFIED` snapshot for its download date going forward. |
| **NSE Indices Licensed Historical Constituent Data** (NSE Data & Analytics) | Licensed (paid) | **Yes** (authoritative) | **Yes** (historical changes incl. removals/mergers/delistings) | Commercial SFTP / archive | Requires commercial license & fee quote; redistribution prohibited without agreement. |
| **Institutional Vendors** (e.g., CMIE Prowess, LSEG/Refinitiv, Bloomberg, S&P Capital IQ, FactSet) | Licensed (paid) | **Yes** | **Yes** (verify explicit delisted coverage in contract) | Vendor API / flat files | High institutional pricing; confirm exact `ISIN` + effective date + announcement date fields before procurement. |
| **Self-Collected Forward Snapshots** (daily/monthly download going forward) | Free (INR 0) | Forward-only (from today onward) | Yes, *only* for future dates observed | CSV saved to `data/raw/` | Cannot reconstruct past years (e.g., 2016–2025) retroactively. |

---

## 2. Explicit Verdict
- **Historical survivorship-safe Nifty 500 membership (past 10+ years):** **`BLOCKED`** under INR 0 free-only constraints unless either:
  1. A **licensed historical constituent dataset** is procured, **or**
  2. Official NSE Indices reconstitution press releases/circulars are manually compiled, verified, and reconciled against historical bhavcopies with `ISIN` keys.
- **Current Nifty 500 snapshot:** Must **never** be backfilled as historical membership.

---

## 3. Recommended Phased Path (Pending Approval)
1. **Immediate (INR 0):** Capture the current official Nifty 500 constituent CSV into `data/raw/nifty_indices/` strictly tagged for its snapshot date (`PARTIALLY_VERIFIED`, forward-only baseline — no backfill).
2. **Short-term (INR 0 research):** Upgrade `universe.py` to support `ISIN`-primary membership records + `VERIFIED` / `PARTIALLY_VERIFIED` / `UNVERIFIED` statuses + survivorship-bias checks.
3. **Production-grade backtesting:** Procure licensed historical Nifty 500 constituent + corporate-action + delisted security archive before claiming survivorship-bias-free empirical backtest results.
