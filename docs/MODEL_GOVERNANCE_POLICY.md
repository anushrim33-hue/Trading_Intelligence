# Model Governance Policy

Sequential lifecycle:
`RESEARCH → DEVELOPMENT → INTERNAL_VALIDATION → INDEPENDENT_VALIDATION → APPROVED_FOR_PAPER_TRADING → PAPER_MONITORING → RETIRED / REJECTED`

- No stage skipping allowed.
- `auto`, `system`, `model`, and `self` approvers are rejected with `PermissionError`.
- Every transition requires explicit human `approver` and non-empty `rationale` and appends an immutable `GovernanceAuditEvent`.
- Phase 4 and Phase 7 risk controls remain independent and authoritative.
