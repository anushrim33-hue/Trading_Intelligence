# Phase 11.4 — Official Source Catalog (₹0 Public vs. Licensed)

**Date:** 2026-12-28  
**Quality Tiers:** `OFFICIAL_PRIMARY` | `OFFICIAL_SECONDARY` | `UNVERIFIED` | `UNAVAILABLE`

---

| Source | Classification | Cost | Publicly Accessible? | What It Provides | Key Limitations |
|---|---|---|---|---|---|
| **NSE Indices Press Releases** (`https://www.niftyindices.com/press-release` & `/Press_Release/*.pdf`) | **`OFFICIAL_PRIMARY`** | ₹0 | Yes (confirmed for 2017–2026 in search & 2026 live download) | Authoritative semi-annual & ad-hoc additions/removals, publication date, effective date | Publishes **Company Name + Symbol only (no `ISIN`)**; requires manual pairing with bhavcopies |
| **NSE CM-UDiFF Common Bhavcopy Final (zip)** (`https://www.nseindia.com/all-reports`) | **`OFFICIAL_PRIMARY`** | ₹0 | Yes (confirmed for Mar/Sep/Nov/Dec 2026) | Authoritative `TradDt`, `ISIN`, `TckrSymb`, `SctySrs`, OHLCV | Pre-2024 archives use legacy bhavcopy CSV schema; must be mapped carefully without inventing fields |
| **NSE Capital Market Circulars / Corporate Action Notices** | **`OFFICIAL_PRIMARY`** | ₹0 | Partial (public portal) | Mergers, demergers, symbol changes, ISIN changes, suspensions, delistings | Fragmented across individual PDFs/notices |
| **NSE Indices Current Constituent List CSV** (`niftyindices.com`) | **`OFFICIAL_SECONDARY`** *(snapshot only)* | ₹0 | Yes | Current-day constituent list (`500` stocks) | **NOT valid for historical backfill.** Usable strictly as a forward-only anchor dated on retrieval day |
| **NSE Data & Analytics Licensed Historical Constituents** | **`OFFICIAL_PRIMARY`** | Paid | No (commercial license) | Complete authoritative historical constituents + changes | Outside ₹0 budget |
| **Third-party retail blogs / scraped GitHub lists** | **`UNVERIFIED`** | ₹0 | Yes | Informal historical lists | **Rejected** — no official provenance, high error/survivorship risk |
| **Single free 10-year machine-readable Nifty 500 PIT constituent CSV** | **`UNAVAILABLE`** | ₹0 | No | N/A | Does not exist as a free official download |
