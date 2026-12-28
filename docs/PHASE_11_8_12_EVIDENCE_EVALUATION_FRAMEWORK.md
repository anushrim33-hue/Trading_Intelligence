# Phase 11.8.12 — Evidence Evaluation Framework

**Date:** `2026-12-28`

## Deterministic Checks
- `isin_format_valid` (`^IN[A-Z0-9]{10}$`)
- `event_type_valid` (`ADDITION`, `REMOVAL`, `REVOCATION`)
- `effective_date_valid` (`YYYY-MM-DD`)
- `sha256_valid` (64-char lowercase hex)
- `source_doc_present` (non-empty)
- `conflict_status_clear` (`NONE` / `RESOLVED_FROM_SOURCE_MANIFEST`)
- `not_revocation_event`

## Real `1,125`-Event Baseline Distribution
- **`SUPPORTED`:** **`1,123`** *(deterministic checks passed — human PDF inspection still required!)*
- **`POTENTIAL_CONFLICT`:** **`2`** *(the `2` `2024` `REVOCATION` events: `IREDA`, `VGUARD`)*
- **`CONTRADICTED`:** **`0`**
- **`INSUFFICIENT_EVIDENCE`:** **`0`**
- **Human decisions altered:** **`0`** (`1,125 / 1,125 PENDING_REVIEW`).
