"""Versioned SQLAlchemy schema migration runner (SQLite tested; PostgreSQL target).

Note: ``alembic`` and ``psycopg`` are NOT installed in this environment. This runner
provides deterministic, version-controlled upgrade/downgrade migrations tracked in
``schema_migrations`` with foreign-key enforcement. PostgreSQL execution remains
UNVERIFIED until tested against a live PostgreSQL instance.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

from sqlalchemy import Engine, create_engine, inspect, text

from app.shared.db.models import Base
from app.shared.db import paper_models  # noqa: F401 — ensure ORM metadata registration


@dataclass(frozen=True)
class MigrationStep:
    version: str
    description: str
    upgrade: Callable[[Engine], None]
    downgrade: Callable[[Engine], None]


def _m0001_upgrade(engine: Engine) -> None:
    Base.metadata.create_all(engine)


def _m0001_downgrade(engine: Engine) -> None:
    # Intentionally non-destructive guard: only drop Phase 10.2 auxiliary tables on explicit downgrade.
    with engine.begin() as conn:
        for table in ("revoked_tokens", "governed_models"):
            if inspect(engine).has_table(table):
                conn.execute(text(f"DROP TABLE {table}"))


def _m0002_upgrade(engine: Engine) -> None:
    insp = inspect(engine)
    if insp.has_table("paper_accounts"):
        cols = {c["name"] for c in insp.get_columns("paper_accounts")}
        if "owner_id" not in cols:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE paper_accounts ADD COLUMN owner_id VARCHAR(64)"))
    if insp.has_table("paper_orders"):
        cols = {c["name"] for c in insp.get_columns("paper_orders")}
        with engine.begin() as conn:
            if "client_order_id" not in cols:
                conn.execute(text("ALTER TABLE paper_orders ADD COLUMN client_order_id VARCHAR(128)"))
            if "payload_hash" not in cols:
                conn.execute(text("ALTER TABLE paper_orders ADD COLUMN payload_hash VARCHAR(64)"))


def _m0002_downgrade(_engine: Engine) -> None:
    # Documented no-op on SQLite because dropping columns safely requires table rebuild.
    pass


MIGRATIONS: tuple[MigrationStep, ...] = (
    MigrationStep(
        version="0001_initial_phase10_2_schema",
        description="Create Phase 0-10.2 tables including users, revoked_tokens, governed_models, schema_migrations.",
        upgrade=_m0001_upgrade,
        downgrade=_m0001_downgrade,
    ),
    MigrationStep(
        version="0002_ownership_and_idempotency_columns",
        description="Ensure owner_id on paper_accounts and client_order_id/payload_hash on paper_orders.",
        upgrade=_m0002_upgrade,
        downgrade=_m0002_downgrade,
    ),
)


def _ensure_migrations_table(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE IF NOT EXISTS schema_migrations ("
                "version VARCHAR(64) PRIMARY KEY, "
                "description VARCHAR(255) NOT NULL, "
                "applied_at TIMESTAMP NOT NULL)"
            )
        )


def get_applied_migrations(database_url: str) -> list[str]:
    engine = create_engine(database_url, future=True)
    _ensure_migrations_table(engine)
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT version FROM schema_migrations ORDER BY version ASC")).fetchall()
    return [r[0] for r in rows]


def run_upgrades(database_url: str) -> list[str]:
    engine = create_engine(database_url, future=True)
    _ensure_migrations_table(engine)
    applied = set(get_applied_migrations(database_url))
    newly_applied: list[str] = []
    for step in MIGRATIONS:
        if step.version in applied:
            continue
        step.upgrade(engine)
        with engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO schema_migrations (version, description, applied_at) "
                    "VALUES (:version, :description, :applied_at)"
                ),
                {
                    "version": step.version,
                    "description": step.description,
                    "applied_at": datetime.now(timezone.utc),
                },
            )
        newly_applied.append(step.version)
    return newly_applied


def run_downgrade_last(database_url: str) -> str | None:
    engine = create_engine(database_url, future=True)
    _ensure_migrations_table(engine)
    applied = get_applied_migrations(database_url)
    if not applied:
        return None
    target_version = applied[-1]
    step = next(m for m in MIGRATIONS if m.version == target_version)
    step.downgrade(engine)
    with engine.begin() as conn:
        conn.execute(
            text("DELETE FROM schema_migrations WHERE version = :version"),
            {"version": target_version},
        )
    return target_version
