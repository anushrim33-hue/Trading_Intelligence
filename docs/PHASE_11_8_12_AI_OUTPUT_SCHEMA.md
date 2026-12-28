# Phase 11.8.12 — AI Output Schema

**Date:** `2026-12-28`

```json
{
  "recommendation_id": "AIREC_<12_HEX>",
  "event_id": "N500_...",
  "evaluator_mode": "RULE_BASED_BASELINE",
  "evaluator_version": "v1.0.0",
  "recommendation": "SUPPORTED | CONTRADICTED | INSUFFICIENT_EVIDENCE | POTENTIAL_CONFLICT | NOT_EVALUATED",
  "confidence": 0.85,
  "checks": {
    "isin_format_valid": true,
    "event_type_valid": true,
    "effective_date_valid": true,
    "sha256_valid": true,
    "source_doc_present": true,
    "conflict_status_clear": true,
    "not_revocation_event": true
  },
  "explanation": "...",
  "corporate_action_note": null,
  "evaluated_at_utc": "2026-12-28T00:00:00+00:00",
  "human_decision_altered": false
}
```
