# Phase 11.3.4 — Real Historical Universe Evidence Acquisition Pilot Report

**Date:** 2026-12-28  
**Track:** A — Positional Only  
**Status:** **2 official PDFs acquired & archived; 116 real NIFTY 500 events extracted → 116 `PENDING_REVIEW` (0 auto-approved).**  
**Machine-Readable Evidence Ledger:** `data/manifests/phase_11_3_4_evidence_pilot.json`

---

## 1. Official Source Documents Acquired & Archived

| Source ID | Title | Publication Date | Effective Date | Size (bytes) | SHA-256 | Official URL |
|---|---|---|---|---|---|---|
| `NSEI_PR_20260223_N500` | *Replacements in indices w.e.f. March 30, 2026* (`ind_prs23022026.pdf`) | `2026-02-23` | `2026-03-30` | `943729` | `cb5830aff1e8715997d9204509315f393ed961838ebc14e986fcb800c62e5a0b` | `https://www.niftyindices.com/Press_Release/ind_prs23022026.pdf` |
| `NSEI_PR_20260810_N500` | *Replacements in indices w.e.f. September 30, 2026* (`ind_prs10082026.pdf`) | `2026-08-10` | `2026-09-30` | `983307` | `56a3d162e4aabd8767686010afb01eb8dd21dc089d5cf8995a8a34091eef9bff` | `https://www.niftyindices.com/Press_Release/ind_prs10082026.pdf` |

*(Originals preserved unmodified in `data/raw/nifty_indices/evidence/` and archived immutably via `UniverseEvidencePipeline` into `data/raw/nifty_indices/evidence_archive/`.)*

---

## 2. Extracted NIFTY 500 Events Summary

| Source ID | Review Effective Date | Removals | Additions | Total Events | ISINs Supplied in PDF? |
|---|---|---|---|---|---|
| `NSEI_PR_20260223_N500` | `2026-03-30` (close of `2026-03-27`) | `31` | `31` | `62` | **No** (Company Name + Symbol only) |
| `NSEI_PR_20260810_N500` | `2026-09-30` (close of `2026-09-29`) | `27` | `27` | `54` | **No** (Company Name + Symbol only) |
| **Total** | **2 semi-annual reviews (2026)** | **`58`** | **`58`** | **`116`** | **0 / 116** |

*(Notable real-world cross-review continuity observed: `SPLPETRO` and `TRAVELFOOD` were included w.e.f. `2026-03-30` and excluded w.e.f. `2026-09-30`; `INOXINDIA`, `KIRLOSBROS`, and `KSB` were excluded w.e.f. `2026-03-30` and re-included w.e.f. `2026-09-30`.)*

---

## 3. Evidence Coverage Report (`UniverseEvidencePipeline.coverage_report()`)

| Metric | Count |
|---|---|
| Documents registered | **`2`** |
| Total events extracted | **`116`** |
| `PENDING_REVIEW` | **`116`** |
| `VERIFIED` (auto-approved = `0`) | **`0`** |
| `REJECTED` | **`0`** |
| `CONFLICTED` | **`0`** |
| Quarantined (`MISSING_ISIN`) | **`116`** |
| Conflict records | **`0`** |
| **Verified historical Nifty 500 coverage** | **`0.0%`** |

---

## 4. Key Governance Finding
Official NSE Indices press-release PDFs contain **Company Name + Symbol ONLY — they do NOT include `ISIN`**. Per Phase 11.3.2/11.3.3 rules, **`UniverseEvidencePipeline` quarantined all 116 events with `MISSING_ISIN` and kept them in `PENDING_REVIEW`**. Resolving those ISINs requires matching each symbol against the official NSE bhavcopy for its exact **effective date** (`2026-03-27`/`2026-03-30` and `2026-09-29`/`2026-09-30`), followed by explicit human review.

---

## 5. Boundaries Preserved
- No CAPTCHA, auth, or anti-bot bypass used; both PDFs downloaded directly from `https://www.niftyindices.com`.
- Zero invented constituents, zero guessed ISINs, zero current-constituent backfill.
- Original NSE 20-session pilot files untouched.
- No models trained, no factor performance calculated, no broker connected.
- **STOP:** Awaiting human review before ISIN resolution or further historical collection.
