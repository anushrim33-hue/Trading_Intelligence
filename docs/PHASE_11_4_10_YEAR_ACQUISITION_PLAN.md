# Phase 11.4 — 10-Year Historical Universe Acquisition Plan (₹0 Budget)

**Date:** 2026-12-28  
**Target Window:** `2017` → `2026` (**20 semi-annual cycles** + ad-hoc replacements)  
**Status:** **PLAN ONLY** — no mass downloads started; awaiting approval.

---

## 1. Priority Order (Per Reconstitution Cycle)
1. **Official source document:** Download original NSE Indices press release PDF into `data/raw/nifty_indices/evidence/YYYY/` (never overwrite).
2. **Metadata & SHA-256 registration:** Register `source_id`, `publisher`, `document_title`, `original_url`, `publication_date`, `effective_date`, `retrieval_date`, `sha256` via `UniverseEvidencePipeline`.
3. **Structured addition/removal extraction:** Extract `ADDITION` / `REMOVAL` events (Company Name + Symbol + Effective Date) into **`PENDING_REVIEW`**.
4. **Historical symbol-to-ISIN evidence:** Download pre-effective-date & effective-date official NSE bhavcopies into `data/raw/nse/identity_evidence/YYYY/`, validate checksums & duplicates, and link `ISIN` direction-strictly (`REMOVAL` on pre-date; `ADDITION` on effective date).
5. **Ad-hoc corporate-action & notice sweep:** Collect between-review replacement press releases (mergers, `BZ`/suspension shifts, delistings).
6. **Manual human verification:** Explicit reviewer approval via `UniverseEvidencePipeline.review_event()` — zero auto-approvals.
7. **Anchor snapshot check:** Note explicitly that reconstructing a complete 500-stock historical panel requires at least one verified full constituent anchor snapshot (either current anchor walked backward with *all* verified semi-annual + ad-hoc deltas, or a licensed historical anchor).

---

## 2. Batch Execution Roadmap
- **Batch 1 (Recommended Next):** **2025** (March & September semi-annual reviews: 2 PDFs + 4 bhavcopies).
- **Batch 2:** **2023–2024** (4 semi-annual reviews + key ad-hoc circulars e.g. HDFC amalgamation Jul 2023, Tata Motors DVR Aug 2024).
- **Batch 3:** **2021–2022** (4 semi-annual reviews + ad-hoc circulars).
- **Batch 4:** **2019–2020** (4 semi-annual reviews + legacy bhavcopy schema adapter check + COVID/Yes Bank ad-hoc circulars).
- **Batch 5:** **2017–2018** (4 semi-annual reviews + SBI associate banks merger Mar 2017).

## 3. Archive & Validation Standards
- **Archive layout:** `data/raw/nifty_indices/evidence/{year}/` and `data/raw/nse/identity_evidence/{year}/` (immutable).
- **Legacy format note:** Pre-2024 NSE bhavcopies use the legacy CSV schema (`SYMBOL, SERIES, OPEN, HIGH, LOW, CLOSE, ..., ISIN, TIMESTAMP`) rather than CM-UDiFF (`TckrSymb, SctySrs, ...`); map explicitly in a separate staging parser without mutating raw files.
- **Stop Rule:** Stop after Batch 1 review before scaling to Batches 2–5.
