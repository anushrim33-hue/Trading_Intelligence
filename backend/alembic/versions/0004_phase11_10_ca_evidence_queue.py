"""Add ca_investigation_queue and evidence_acquisition_record tables (Phase 11.10 Part A).

Revision ID: 0004_phase11_10_ca_queue
Revises: 0003_phase11_8_13_ai_review
Create Date: 2026-12-28
"""

from __future__ import annotations

from alembic import op

from app.shared.db.ca_evidence_repo import _CAEvidenceBase

revision = "0004_phase11_10_ca_queue"
down_revision = "0003_phase11_8_13_ai_review"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    # Additive only: creates ca_investigation_queue and evidence_acquisition_record.
    _CAEvidenceBase.metadata.create_all(bind=bind, checkfirst=True)


def downgrade() -> None:
    # Reversible schema rollback limited strictly to the two new Phase 11.10 Part A tables.
    op.drop_table("evidence_acquisition_record")
    op.drop_table("ca_investigation_queue")
