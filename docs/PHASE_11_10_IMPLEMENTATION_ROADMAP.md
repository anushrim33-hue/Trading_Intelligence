# PHASE 11.10 — IMPLEMENTATION ROADMAP

**Date:** `2026-12-28`  
**Mode:** **PLANNING ONLY** (implementation awaits explicit user approval)

## Recommended Implementation Sequence

| Order | Workstream | Scope | Key Dependency | Effort Estimate |
| :--- | :--- | :--- | :--- | :--- |
| **Step 1** | **Non-destructive DB & Evidence Queue (`0004`)** | Add optional `ca_investigation_queue` + `evidence_acquisition_record` tables (upgrade/downgrade tested on SQLite & host PostgreSQL) | Explicit approval | Small |
| **Step 2** | **Membership Pilot Review Execution (`25` events)** | Complete Practice Mode (`5` curated cases, zero DB impact) then authenticated human review of `PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv` with plain-language checklist (`PHASE_11_10_HUMAN_REVIEWER_ENABLEMENT_PLAN.md`); independent QA gate before expanding | Authorized human reviewer + JWT | Human-paced |
| **Step 3** | **41 `CRITICAL` ISIN Transition Circulars** | Acquire, hash, archive, and human-verify official NSE corporate-action circulars; link verified actions into `CorporateActionRegistry` | Official NSE/BSE/issuer archive access | Medium-High |
| **Step 4** | **Full Membership Review (`1,100` remaining)** | Batch by year (`2017–2026`), prioritizing `HIGH` (`13` events) then standard cycles; AI provides read-only evidence comparison only | Step 2 workflow validated | Human-paced |
| **Step 5** | **Tiered CA Investigation (`8,005` ISINs)** | Run resumable worker: Tier 2 (Nifty 500 ISINs) → Tier 3 (liquid EQ) → Tier 4 (long-tail); classify every investigated ISIN honestly | Step 1 queue ready | High (ongoing) |
| **Step 6** | **API, Review UI & Eligibility Refresh** | Wire `/remediation/ca-queue` & `/transitions`; update eligibility gates to reflect *actual* verified counts; generate materialized content fingerprints | Steps 3–5 milestones | Medium |
| **Step 7** | **Track B Intraday Vendor Decision** | User approves or defers licensed intraday data budget; keep Track B `BLOCKED` if deferred | Budget/licensing decision | Decision-gated |
| **Step 8** | **Independent Audit & Full Regression** | Run full pytest suite, host PostgreSQL migration test, `npm run build`, live browser audit, and Phase 11.10 acceptance report | Steps 1–7 complete | Small |

## Key Milestone Gate
Once **Steps 2 + 3 + Tier 2 of Step 5** complete, the system can safely unlock a **scoped, explicitly dated subset** for adjusted-return / survivorship-aware Track A research — **without** waiting for all `5,300+` illiquid Tier 4 ISINs.
