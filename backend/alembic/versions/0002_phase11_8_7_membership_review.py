"""Add persistent historical Nifty 500 membership review tables (Phase 11.8.7).

Revision ID: 0002_phase11_8_7_review
Revises: 0001_baseline_phase10_3
Create Date: 2026-12-28
"""

from __future__ import annotations

from alembic import op

from app.shared.db.membership_review_repo import _ReviewBase

revision = "0002_phase11_8_7_review"
down_revision = "0001_baseline_phase10_3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    # Non-destructive: creates missing review tables & indexes only; preserves all existing records.
    _ReviewBase.metadata.create_all(bind=bind, checkfirst=True)


def downgrade() -> None:
    # Intentionally conservative / irreversible data-preservation policy:
    # historical membership review decisions and audit entries must never be silently dropped.
    return None
