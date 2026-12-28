# Phase 11.3.2 — Historical Universe Evidence Ingestion Plan

**Date:** 2026-12-28  
**Track:** A — Positional Only  
**Status:** **DESIGN ONLY** — ingestion NOT yet implemented; awaiting review and explicit approval.

---

## 1. Existing Building Blocks Reused
- `backend/app/shared/security_master/historical_universe.py` — `ISIN`-primary `HistoricalUniverseRegistry`, `HistoricalMembershipRecord`, `MembershipVerificationStatus`, `MembershipChangeType`, `audit_survivorship_safety`.
- `backend/app/shared/security_master/identity.py` — `SecurityIdentityRegistry` for dated `ISIN ↔ symbol` resolution (keeps unresolved multi-ISIN cases separate).
- `backend/app/shared/security_master/universe.py` — legacy `symbol`-keyed lookup (preserved unchanged).

---

## 2. Official Evidence Sources
1. **NSE Indices Press Releases / Reconstitution Circulars** (primary free public event evidence): semi-annual index replacements (March & September) and ad-hoc corporate-action replacements.
2. **NSE Capital Market Circulars / Exchange Notices**: suspensions, mergers, delistings, ISIN changes, and symbol renames.
3. **Nifty Indices Current Constituent CSV** (`niftyindices.com`): forward-only baseline snapshot strictly tagged `PARTIALLY_VERIFIED` for its download date (never backfilled historically).
4. **Licensed Historical Index Constituent Feed** *(optional commercial upgrade)*: NSE Data & Analytics or institutional vendor archives if complete 10+ year daily history is required.

*(Zero scraping of restricted endpoints; zero bypassing authentication/CAPTCHAs; preserve all original evidence files unmodified inside `data/raw/nifty_indices/evidence/`.)*

---

## 3. Source Document Metadata Schema

| Field | Type | Required | Description |
|---|---|---|---|
| `source_id` | `str` | Yes | Immutable unique document ID (e.g., `NSEI_PR_20260901_001`) |
| `publisher` | `str` | Yes | e.g., `NSE Indices Limited`, `NSE India` |
| `document_title` | `str` | Yes | Exact published title |
| `publication_date` | `date` | Yes | Date document was published (maps to `announcement_date`) |
| `available_at` | `datetime` (UTC) | Yes | Earliest conservative UTC point-in-time availability timestamp |
| `effective_date` | `date \| None` | No | Stated effective date of constituent change (`None` if missing — never invented) |
| `retrieval_date` | `datetime` (UTC) | Yes | UTC timestamp when file was obtained |
| `original_url` | `str` | Yes | Official public URL |
| `raw_file_path` | `str` | Yes | Immutable path under `data/raw/` |
| `sha256` | `str` | Yes | SHA-256 hex digest of original unmodified file |
| `verification_status` | `enum` | Yes | `VERIFIED` / `PARTIALLY_VERIFIED` / `UNVERIFIED` |

---

## 4. Extraction Schema (Per Constituent Event)
Each parsed event row captures:
- `source_id` (foreign link to source document metadata)
- `index_name` (`NIFTY 500`)
- `change_type` (`ADDITION`, `REMOVAL`, `SUSPENSION`, `DELISTING`, `RECONSTITUTION`, `INITIAL_SNAPSHOT`)
- `isin` (nullable **only** if missing in source document — flags event as `UNVERIFIED` / quarantined, never guessed!)
- `symbol` (as published in the circular)
- `effective_date` (nullable if absent — never guessed!)
- `raw_excerpt` (source table/row text for human auditability)
- `verification_status` (`VERIFIED`, `PARTIALLY_VERIFIED`, `UNVERIFIED`)

---

## 5. Evidence Verification & Conflict Handling Rules
1. **Missing `ISIN`:** Do **not** silently guess from today's ticker list. Attempt lookup strictly via `SecurityIdentityRegistry.lookup_isin_by_symbol(symbol, effective_date)`; if no exact date-matched record exists, mark event `UNVERIFIED` and route to `data/quarantine/universe_evidence/`.
2. **Conflicting Documents:** If two documents disagree on `effective_date`, `ISIN`, or `change_type` for the same event:
   - Never silently overwrite.
   - Retain both records in an append-only conflict log.
   - Prefer an official corrigendum/superseding exchange circular **only** when explicitly dated later with reference to the prior circular; otherwise hold both as `UNVERIFIED` for human review.
3. **Connecting Verified Evidence → `HistoricalUniverseRegistry`:**
   - Only events passing format, checksum, `ISIN`, and `effective_date` validation are converted into `HistoricalMembershipRecord` entries (`[effective_from, effective_to)`).
   - `ADDITION` opens `[effective_date, None)`.
   - `REMOVAL` closes the prior open interval's `effective_to = effective_date`.
   - `HistoricalUniverseRegistry._validate()` guarantees zero duplicates and zero overlapping intervals.
   - Any missing price record in bhavcopies remains neutral (`price_absent_not_inferred_delisting`) — never inferred as a delisting event.

---

## 6. Stop Condition
Do **not** implement the evidence ingestion parser or populate historical constituent records until this plan and `docs/PHASE_11_3_2_SOURCE_COVERAGE_REPORT.md` are reviewed and approved.
