# Phase 11.3 — Historical Universe Reconstruction & Survivorship-Bias Control Plan

**Date:** 2026-12-28  
**Track:** A — Positional Only  
**Status:** **DESIGN / PLAN ONLY** — awaiting review and explicit approval before implementation.

---

## 1. Existing Architecture Findings
- **`backend/app/shared/security_master/universe.py` (`UniverseMembershipService`)**:
  - Uses half-open `[effective_from, effective_to)` intervals and optional `available_at <= as_of`.
  - **Gap identified:** currently keys on `symbol` rather than **`ISIN`**. Given the **5 ticker changes** and **4 ISIN changes** already observed inside just 20 sessions (`2026-11-27` → `2026-12-24`), keying membership solely on `symbol` risks silent identity drift or unintended merging.
- **`backend/app/shared/security_master/identity.py` (`SecurityIdentityRegistry`)**:
  - Already uses **`ISIN`** as primary key, enforces uniqueness and non-overlapping validity intervals, and isolates unresolved multi-ISIN cases (`BOSCHLTD`, `INTERARCH`, `KAPSTON`, `SPAL`).

---

## 2. Target Effective-Dated Membership Schema (`ISIN`-Primary)

| Field | Type | Requirement |
|---|---|---|
| `index_name` | `str` | Canonical index identifier (e.g., `NIFTY 500`) |
| `isin` | `str` | **Primary security identifier** (never merge different ISINs by ticker) |
| `symbol_at_event` | `str` | Ticker as published on the exchange/index notice (audit reference) |
| `effective_from` | `date` (UTC) | Inclusive start date of membership |
| `effective_to` | `date \| None` (UTC) | Exclusive end date (`None` only when currently active as of last verified snapshot) |
| `announcement_date` | `date \| None` | Official index press-release / circular date |
| `available_at` | `datetime` (UTC) | Point-in-time availability timestamp (must be `<= as_of` for historical queries) |
| `change_type` | `enum` | `INITIAL_SNAPSHOT`, `ADDITION`, `REMOVAL`, `SUSPENSION`, `DELISTING`, `RECONSTITUTION` |
| `source_id` | `str` | Provenance identifier (official circular URL / vendor dataset ID) |
| `verification_status` | `enum` | `VERIFIED` / `PARTIALLY_VERIFIED` / `UNVERIFIED` |
| `notes` | `str \| None` | Caveats (e.g., unresolved ISIN transition or missing announcement timestamp) |

---

## 3. Rules for Additions, Removals & Missing Dates
1. **No invented dates:** If an addition/removal effective date is absent from the source record, keep it explicit `NULL` and mark the record `UNVERIFIED` — never backfill from surrounding dates.
2. **Half-open intervals:** Membership matches `effective_from <= as_of < effective_to` (or `effective_to IS NULL`).
3. **Never infer delisting from missing prices:** Absent bhavcopy rows remain neutrally classified (`ABSENT_AT_WINDOW_END`, `INTERMITTENT_GAP`, etc.) until confirmed by an official exchange notice.
4. **Point-in-time preservation:** Re-querying an earlier `as_of` date must return the exact membership known on that date (including stocks later removed, suspended, or delisted).

---

## 4. Verification Status Definitions
- **`VERIFIED`:** Membership interval, `ISIN`, `effective_from`, `effective_to`, and `available_at` confirmed directly from an authoritative primary source (official NSE Indices circular/archive or licensed point-in-time vendor dataset).
- **`PARTIALLY_VERIFIED`:** Constituent snapshot observed at a point in time (e.g., downloaded monthly/semi-annual list), but continuous daily addition/removal effective dates or announcement timestamps are incomplete.
- **`UNVERIFIED`:** Derived from secondary/incomplete sources or missing `ISIN` / `effective_from` / provenance metadata. Must **not** be used to claim survivorship-bias-free backtests.

---

## 5. Survivorship-Bias & Data-Quality Checks (Implementation Gate)
- Constituent count check per trading date (flag unexpected deviations from expected `500` members in `NIFTY 500`).
- Zero duplicate `(index_name, isin)` active on the same date.
- Zero overlapping `[effective_from, effective_to)` intervals for the same `(index_name, isin)`.
- `effective_to > effective_from` wherever `effective_to` is non-null.
- `available_at <= as_of` enforced on every point-in-time lookup.
- Cross-check active index ISINs against daily bhavcopy `ISIN`s; report unmatched members explicitly without silently dropping or substituting them.
- Track % of `VERIFIED` vs `PARTIALLY_VERIFIED` vs `UNVERIFIED` records in every dataset quality report.

---

## 6. Stop Condition
Do **not** implement the schema upgrade or ingest constituent files until this plan and `docs/PHASE_11_3_DATA_SOURCE_AUDIT.md` are reviewed and approved.
