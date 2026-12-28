"""Baseline Phase 10.3 schema migration (non-destructive for existing databases).

Revision ID: 0001_baseline_phase10_3
Revises: None
Create Date: 2026-12-28
"""

from __future__ import annotations

from alembic import op
from sqlalchemy import inspect, text

from app.shared.db import paper_models  # noqa: F401
from app.shared.db.models import Base

revision = "0001_baseline_phase10_3"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    # Non-destructive: creates missing tables only, never drops or overwrites existing records.
    Base.metadata.create_all(bind=bind, checkfirst=True)

    # Ensure Phase 10.2 columns exist on pre-existing tables created in earlier phases
    insp = inspect(bind)
    if insp.has_table("paper_accounts"):
        cols = {c["name"] for c in insp.get_columns("paper_accounts")}
        if "owner_id" not in cols:
            bind.execute(text("ALTER TABLE paper_accounts ADD COLUMN owner_id VARCHAR(64)"))
    if insp.has_table("paper_orders"):
        cols = {c["name"] for c in insp.get_columns("paper_orders")}
        if "client_order_id" not in cols:
            bind.execute(text("ALTER TABLE paper_orders ADD COLUMN client_order_id VARCHAR(128)"))
        if "payload_hash" not in cols:
            bind.execute(text("ALTER TABLE paper_orders ADD COLUMN payload_hash VARCHAR(64)"))


def downgrade() -> None:
    # Intentionally conservative: only drops auxiliary session/revocation table so
    # historical paper accounts, ledgers, governance, and audit logs are never destroyed.
    bind = op.get_bind()
    insp = inspect(bind)
    if insp.has_table("revoked_tokens"):
        op.drop_table("revoked_tokens")
