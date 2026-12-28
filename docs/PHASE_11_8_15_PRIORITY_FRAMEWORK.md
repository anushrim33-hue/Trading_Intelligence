# Phase 11.8.15 — Remediation Priority Framework

**Implementation:** `backend/app/shared/security_master/remediation_engine.py` (`compute_priority_score`)  
**Scale:** Deterministic `0–100` score (no black-box ML, no silent discarding of unresolved cases)

## Scoring Dimensions & Weights

| Dimension | Max Points | Rationale |
| :--- | ---: | :--- |
| **Research Impact** | `30` | Revocations (`30`), pilot events (`24`), membership-linked ISIN breaks (`26`), standard events (`18`). |
| **Affected Events / Sessions** | `20` | Membership-linked ISIN transitions (`16`), pilot items (`12`), other transitions (`10`), standard events (`8`). |
| **Evidence Availability** | `20` | Missing from disk (`20`), unresolved transition circular (`18`), manifest ID resolved via SHA-256 fallback (`10`), exact filename match on disk (`4`). |
| **Corporate-Action Relevance** | `15` | Confirmed ISIN transition (`15`), demerger/CA-linked event such as `TATACOFFEE` (`10`), standard (`4`). |
| **Data Integrity Risk** | `15` | Revocation superseding prior notice (`15`), unverified identity transition (`12`), conflict flag (`10`), clean standard (`5`). |
| **Total** | **`100`** | Sum of all 5 bounded components + human-readable explanation string. |

## Priority Tiers

| Tier | Score Range | Operational Meaning |
| :--- | :--- | :--- |
| **`CRITICAL`** | `75–100` | Must resolve before any survivorship-safe or adjusted-price model training (e.g., all `41` ISIN transitions). |
| **`HIGH`** | `55–74` | Review first in human-review queue (e.g., `2` `REVOCATION` events + key pilot/SHA-fallback items). |
| **`MEDIUM`** | `35–54` | Standard human-review queue batch. |
| **`LOW`** | `0–34` | Residual low-risk backlog. |

## Controlled Evidence Acquisition Rules
1. **Authority hierarchy:** `NSE_CIRCULAR` > `NIFTY_INDICES_NOTICE` > `COMPANY_ANNOUNCEMENT` > `OTHER_AUTHORITATIVE`.
2. **Immutable metadata:** Every registered document stores `source_url`, `retrieval_date`, `publication_date`, `effective_date`, `file_size_bytes`, `sha256`, `linked_security`, and `linked_event_id`.
3. **Strict non-auto-verification:** Newly acquired documents are **always** saved with `verification_status = "DOWNLOADED_PENDING_REVIEW"`. Downloading a file never marks it verified.
4. **Duplicate rejection:** Registering the same `(file_name, sha256)` twice raises `ValueError`.
