# PHASE 11.10 — HUMAN REVIEWER ENABLEMENT PLAN

**Date:** `2026-12-28`  
**Mode:** **PLANNING UPDATE ONLY** (zero approvals, zero migrations, zero production code changes)  
**Target:** Guided Learning & Review Workflow for the `25`-event pilot (`PHASE_11_8_11_PILOT_SELECTION_MANIFEST.csv`)

---

## 1. Plain-Language Foundations (No Prior Expertise Assumed)
- **What is historical index membership?** A record of which companies were inside the Nifty 500 on a specific past date. Using *today's* Nifty 500 list to test past strategies causes **survivorship bias** (failed or removed stocks vanish).
- **What is a reconstitution event?** Nifty Indices reviews the index twice a year (March & September) and publishes official PDF press releases listing **additions**, **removals**, and occasionally **revocations** (cancellations of an earlier change before it takes effect).
- **What is an ISIN?** A permanent 12-character security ID (e.g., `INE002A01018`). Symbols/tickers can change or be reused, so we always anchor historical identity to ISIN.
- **What is corporate-action evidence?** Official NSE/issuer notices confirming a split, bonus, consolidation, merger, or demerger — needed to explain price jumps or ISIN changes without distorting historical returns.

---

## 2. What Each Source Document Proves (and Does NOT Prove)

| Document Type | What It **Proves** | What It **Does NOT Prove** |
| :--- | :--- | :--- |
| **Nifty Indices Press Release PDF** | Official planned addition, removal, or revocation, publication date, and effective date. | Does **not** by itself prove the security's historical ISIN or whether a later revocation superseded it. |
| **NSE Daily Bhavcopy (pre/post date)** | Exact historical `symbol`, `ISIN`, `series`, and trading prices on that date. | Does **not** prove index membership or explain why an ISIN changed. |
| **SHA-256 Disk Integrity Check** | The local file bytes are identical to the recorded manifest hash (uncorrupted, untampered). | Does **not** prove the event interpretation or membership decision is correct. |
| **AI Evidence Check (`RULE_BASED_BASELINE`)** | Automated consistency checks (symbol/ISIN/date/hash present). | Is **never** a human approval or legal verification. |
| **Official Corporate-Action Circular** | Exact ratio, ex-date, and restructuring terms (split/bonus/demerger). | Does **not** automatically verify index membership. |

---

## 3. Guided 6-Step Review Checklist (Displayed Per Event)
1. **Open the primary PDF** (verified by `DISK_VERIFIED_EXACT` SHA-256 badge) and locate the highlighted extracted passage.
2. **Verify identity:** Confirm company name, symbol, and historical ISIN match the event record.
3. **Verify action type & effective date:** Confirm `ADDITION`, `REMOVAL`, or `REVOCATION` and check the effective date matches the PDF wording.
4. **Check for revocations / superseding notices:** Confirm no later official notice canceled or modified this event.
5. **Inspect corporate-action context (if flagged):** Check whether a demerger, merger, or ISIN change affects the event (e.g., `TATACOFFEE`).
6. **Classify & record rationale:** Select evidence classification (`SUPPORTED`, `CONTRADICTED`, `INSUFFICIENT_EVIDENCE`, or `CONFLICTING_EVIDENCE`), add plain-language notes citing PDF page/passage, and choose:
   - `APPROVE` (only when all checks pass and evidence is inspected)
   - `REJECT` (contradicted by official source)
   - `MARK_CONFLICTED` (two official documents disagree)
   - `REQUEST_MORE_EVIDENCE` (saves safely as pending — never forces a guess!)

---

## 4. Practice Mode (Zero Production Impact)
- **Sandbox Practice Queue:** `5` curated sample cases (1 clean `ADDITION`, 1 clean `REMOVAL`, 1 `REVOCATION` like `IREDA`, 1 corporate-action demerger like `TATACOFFEE`, 1 insufficient-evidence case).
- **Isolation Guarantee:** Practice mode operates strictly against client-side state or a read-only practice namespace — **never** writes to `membership_review_decision`, `membership_review_event_state`, or `membership_review_audit_log`.
- Shows instant feedback comparing the reviewer's practice classification with documented reference reasoning.

---

## 5. Audit Trail Recorded for Every Real Decision
- `reviewer_user_id` (derived strictly from authenticated JWT)
- `decision` & `evidence_classification` (`SUPPORTED` / `CONTRADICTED` / `INSUFFICIENT_EVIDENCE` / `CONFLICTING_EVIDENCE`)
- `created_at` (UTC timestamp)
- `reviewer_reason` (explicit rationale, min 3 chars)
- `evidence_reference` (document name, SHA-256, and PDF page/passage)
- `evidence_inspected` (explicit checkbox confirmation)
- `decision_version` (optimistic concurrency, append-only history)

---

## 6. Independent Pilot Quality Gate (Before Expanding to `1,100` Events)
- After the `25`-event pilot is completed, conduct an **independent quality review** checking:
  - `100%` of pilot decisions have complete rationale + PDF page references.
  - Both `REVOCATION` events (`IREDA`, `VGUARD`) were handled correctly.
  - Discrepancies or uncertain items were escalated via `REQUEST_MORE_EVIDENCE` / `MARK_CONFLICTED` rather than guessed.
  - Zero AI/automated approvals occurred (`0` non-human reviewer IDs).
- Only after passing this independent pilot review may the workflow expand to the remaining **`1,100`** membership events.
