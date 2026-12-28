# Governance Persistence

- Replaced in-memory model storage with `PersistentGovernanceService` backed by SQLAlchemy table `governed_models` and append-only `governance_decisions`.
- Uniqueness constraint: `(model_type, model_version, track)` prevents duplicate model versions.
- Lifecycle state machine preserved from Phase 9 (`RESEARCH -> DEVELOPMENT -> INTERNAL_VALIDATION -> INDEPENDENT_VALIDATION -> APPROVED_FOR_PAPER_TRADING -> PAPER_MONITORING -> RETIRED`, or `-> REJECTED`).
- Self-approval by `created_by` is blocked unless the approver has role `ADMIN`.
- Holdout-exposed or metrics-empty approvals are rejected with `403`.
- Full model manifests, states, and transition history survive application restarts.
