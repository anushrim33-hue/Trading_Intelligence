# Phase 11.4.3.2 — `TATACOFFEE` Corporate Action Audit

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Security:** `Tata Coffee Limited` (`TATACOFFEE`, `ISIN`: `INE493A01027`)  
**Status:** **`PARTIALLY_VERIFIED`** *(local Nifty Indices removal notice verified; raw `NSE/CML/60172` circular PDF not archived locally — marked honestly as `NOT_VERIFIABLE_FROM_LOCAL_PRIMARY_PDF`)*.

---

## 1. Strict Separation of Concepts

| Concept | Fact / Evidence | Verification Level |
| :--- | :--- | :--- |
| **Index Membership Event** | `REMOVAL` from Nifty 500 w.e.f. `2023-03-31` (`ind_prs17022023_1.pdf`, p. 2, footnote: `* On account of proposed scheme of arrangement for demerger`). | **`VERIFIED_SOURCE` + `VERIFIED_IDENTITY`** (`PENDING_REVIEW`) |
| **Corporate-Action Announcement** | Composite Scheme of Arrangement & Amalgamation involving `TATACOFFEE`, `TCPL Beverages & Foods Ltd. (TBFL)`, and `Tata Consumer Products Ltd. (TCPL)`. | Verified via public official disclosures (PDF not yet locally archived) |
| **Corporate-Action Effective Date** | NCLT-approved effective date: **`2024-01-01`** (over 9 months after the `2023-03-31` index removal). | External official reference (local PDF pending) |
| **Record Date** | **`2024-01-15`** | External official reference (local PDF pending) |
| **Trading Suspension** | NSE Circular **`NSE/CML/60172`** (dated `2024-01-09`): trading suspended w.e.f. **`2024-01-15`** (last trading close: `2024-01-12`). | External official reference (local PDF pending) |
| **Security Identity Transition** | Plantation business demerged to TBFL; remaining business amalgamated into `TCPL`. **No successor `ISIN` invented** for `TATACOFFEE` itself. | Separate from membership event |
| **2023 Trading Continuity** | Traded continuously in `EQ` across all 5 sampled 2023 bhavcopies (`2023-03-29`: `₹201.90` → `2023-09-29`: `₹257.05`). | **`VERIFIED_SOURCE`** |
| **Historical Price Adjustment** | **Not calculated** in this phase. | `NOT_APPLICABLE` |

## 2. Document Availability Gap

- The raw PDF for **`NSE/CML/60172`** (`2024-01-09`) was not mirrored inside `niftyindices.com/press-release` and was not fetched via any unverified third-party mirror or anti-bot bypass.
- **Corrective action:** Manually download and archive `NSE/CML/60172` (and NCLT/company exchange filings) into `data/raw/corporate_actions/` during a future corporate-action backfill pass (`DEF_11_4_3_2_01`, `MEDIUM`).
- **Existing `TATACOFFEE` removal event (`N500_202303_REM_18_TATACOFFEE`) remains untouched and `PENDING_REVIEW`.**
