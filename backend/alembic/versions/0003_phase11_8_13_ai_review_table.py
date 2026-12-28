"""Add separate ai_evidence_recommendation table (Phase 11.8.13).

Revision ID: 0003_phase11_8_13_ai_review
Revises: 0002_phase11_8_7_review
Create Date: 2026-12-28
"""

from __future__ import annotations

from alembic import op

from app.shared.db.ai_review_repo import _AIReviewBase

revision = "0003_phase11_8_13_ai_review"
down_revision = "0002_phase11_8_7_review"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    # Additive only: creates ai_evidence_recommendation; does NOT touch human-review tables.
    _AIReviewBase.metadata.create_all(bind=bind, checkfirst=True)


def downgrade() -> None:
    # Conservative data-preservation policy: never drop append-only recommendation history.
    return None
