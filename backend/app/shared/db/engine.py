"""Central SQLAlchemy engine factory supporting SQLite dev and PostgreSQL pooling."""

from __future__ import annotations

from sqlalchemy import Engine, create_engine, event


def create_app_engine(
    database_url: str,
    *,
    pool_size: int = 10,
    max_overflow: int = 20,
    pool_timeout: int = 30,
) -> Engine:
    """Create a configured SQLAlchemy Engine with pooling for PostgreSQL and FK pragmas for SQLite."""
    if database_url.startswith("sqlite"):
        engine = create_engine(
            database_url,
            future=True,
            connect_args={"check_same_thread": False},
        )

        @event.listens_for(engine, "connect")
        def _enable_fk(dbapi_conn, _conn_record) -> None:
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.close()

        return engine

    return create_engine(
        database_url,
        future=True,
        pool_pre_ping=True,
        pool_size=pool_size,
        max_overflow=max_overflow,
        pool_timeout=pool_timeout,
    )
