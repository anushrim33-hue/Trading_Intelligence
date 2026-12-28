# PHASE 11.10 — DATA EVIDENCE STRATEGY

**Date:** `2026-12-28`  
**Mode:** **PLANNING ONLY** (zero downloads or approvals executed)

## 1. Source Authority Hierarchy
1. **Official NSE Circulars & Corporate Filings** (`nseindia.com` / `nsearchives.nseindia.com`)
2. **Official Nifty Indices Press Releases & Notices** (`niftyindices.com`)
3. **Official BSE Corporate Announcements** (`bseindia.com`, where cross-listed)
4. **Official Company Investor Relations / Stock Exchange Filings**
5. **Other Authoritative Primary Regulators (SEBI / NCLT Orders for mergers/demergers)**

No unofficial blogs, scraped aggregator sites, or synthetic ratios are accepted as primary evidence.

## 2. Membership Review Strategy (`1,125` Events)
- **Batch 1 (`25` events):** Existing `PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv` (includes both `REVOCATION` events and coverage across `2017–2026`).
- **Batch 2 (`13` `HIGH`-priority events):** Any remaining revocation/conflict/SHA-fallback events.
- **Batch 3 (`1,087` events):** Semi-annual cycles (`2017` → `2026`, ~100–125 events per year).
- **AI Assistance Rule:** AI may retrieve PDF page snippets, compare `symbol`/`ISIN`/`effective_date`, and highlight conflicts (`RULE_BASED_BASELINE` or optional LLM), **never** auto-approve or write to `membership_review_decision`.

## 3. Resolution Strategy for `41` Unresolved ISIN Transition Pairs
- Start with pairs overlapping Nifty 500 membership events (priority score `87/100`).
- For each pair: retrieve official NSE circular (split/bonus/consolidation/face-value change/demerger/amalgamation), archive original bytes, record URL, publication date, effective date, ex-date, retrieval UTC timestamp, and SHA-256.
- Link into `CorporateActionRegistry` (`corporate_actions.py`) as `PENDING_REVIEW`; promote to `VERIFIED` only with explicit human `reviewer_identity`.
- If a primary circular cannot be obtained legitimately, keep `INSUFFICIENT_EVIDENCE` and `QUARANTINED`.

## 4. Scalable Investigation Strategy for `8,005` Uninvestigated ISINs
- Resumable, idempotent batch worker ordered by research impact:
  - Tier 1 (`82` ISINs): The `41` transition pairs.
  - Tier 2 (`~700` ISINs): Historical Nifty 500 anchor & event ISINs.
  - Tier 3 (`~2,000` ISINs): Liquid EQ ISINs above median turnover.
  - Tier 4 (`~5,300` ISINs): Remaining long-tail / illiquid / suspended ISINs.
- Explicit terminal states distinguish `NO_ACTION_IDENTIFIED_AFTER_REVIEW` from `NOT_YET_INVESTIGATED`.

## 5. Genuine Historical Intraday Data Evaluation (Track B)

| Option | Authority | Cost | Coverage | Timestamp Integrity | Reproducibility | Recommendation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **NSE Official Historical Intraday (NSE Data & Analytics)** | Highest (exchange primary) | Licensed / paid (varies by history depth) | Multi-year 1m / tick | Exchange-native IST | High (archived immutable files + SHA-256) | **Preferred if budget approved** |
| **Authorized Data Vendor (e.g., Global Datafeeds / TrueData / Refinitiv / Bloomberg)** | Secondary authorized redistributor | Paid subscription | Typically 3–10 yrs 1m/5m | Good (verify bar-start vs bar-end) | Medium-High (requires local immutable snapshot) | **Viable fallback with written license check** |
| **Free / Unofficial Scraped 1m Data** | Low / non-authoritative | ₹0 | Spotty, missing delisted | Unreliable / survivorship biased | Low | **REJECT** |
| **Synthetic Interpolation from Daily OHLCV** | None | ₹0 | N/A | Fabricated | Invalid | **STRICTLY PROHIBITED** |

**Rule:** `Track B` remains **`BLOCKED`** until genuine, licensed historical 1m/5m data is acquired and passes Phase 5/11 timestamp and completeness audits.

## 6. Immutability, Traceability & Reproducibility
- Original raw files are write-once under `data/raw/`.
- Every new evidence item records `source_url`, `retrieval_date`, `publication_date`, `effective_date`, `file_size_bytes`, `sha256`, `authority_tier`, and `verification_status`.
- Derived datasets emit new distinct SHA-256 fingerprints (`source_data_fingerprint` remains preserved; materialized datasets get content-hashed fingerprints separate from spec fingerprints).
