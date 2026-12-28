# Phase 11.4 — Historical Coverage Audit (10-Year Window Target: 2017–2026)

**Date:** 2026-12-28  
**Track:** A — Positional Only | **Budget:** ₹0  
**Status:** **Research & planning milestone ONLY** — no mass downloads started, no pending events approved.

---

## 1. Current Verified Coverage (Strict Accounting)

| Period | Reconstitution Events Acquired | Identity Verified (ISIN) | Human Approved (`VERIFIED`) | Accepted in `HistoricalUniverseRegistry` | Status |
|---|---|---|---|---|---|
| **2017 – 2025** (9 years / 18 semi-annual cycles + ad-hoc events) | `0` | `0` | `0` | `0` | **MISSING** |
| **2026 (March 30 & September 30 reviews)** | `116` (`62` Mar + `54` Sep) | **`116`** | **`0`** (`PENDING_REVIEW`) | **`0`** | **PARTIAL (IDENTITY ONLY)** |
| **Current 20-session NSE bhavcopy pilot (`2026-11-27` → `2026-12-24`)** | N/A (price data, not membership) | N/A | N/A | `0` | **PRICE_PILOT_ONLY** |

**Explicit Statement:** **0 / 20** semi-annual cycles are **membership-verified** inside `HistoricalUniverseRegistry`. Only **2 / 20** cycles (`2026-03-30`, `2026-09-30`) have archived official PDFs and effective-date bhavcopy identity verification — all `116` events remain strictly **`PENDING_REVIEW`**.

---

## 2. Major Coverage Gaps
1. **18 missing semi-annual review cycles** (March & September of 2017–2025).
2. **Ad-hoc / corporate-action replacement press releases** across 2017–2026 (e.g., mergers like HDFC–HDFC Bank in July 2023, DVR cancellations, `Z`/`BZ` category exclusions).
3. **Anchor baseline constituent snapshot** (e.g., exact verified Nifty 500 membership list at the start date of the 10-year window — **you cannot reconstruct a 500-stock universe from additions/removals alone without one verified anchor list!**).
4. **Pre-effective & effective-date NSE bhavcopies** for every historical review and ad-hoc replacement date (required for `ISIN` resolution because NSE Indices PDFs omit `ISIN`).
5. **Human review & sign-off** of all extracted events (including the existing `116` from 2026).

---

## 3. Recommended First Acquisition Batch (Low-Risk, ₹0)
**Batch 1 (2025 Semi-Annual Reviews — 2 PDFs + 4 Bhavcopies):**
- March 2025 semi-annual review PDF + pre-effective & effective-date bhavcopies
- September 2025 semi-annual review PDF + pre-effective & effective-date bhavcopies
- Purpose: prove multi-year backward chaining (`2026 → 2025`) before expanding to 2017–2024.
