"""Database backup and recovery utilities (SQLite verified; PostgreSQL command builder)."""

from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def backup_sqlite_database(source_db: Path, backup_db: Path) -> dict[str, str]:
    """Perform a consistent online SQLite backup using SQLite's native backup API."""
    if not source_db.exists():
        raise FileNotFoundError(f"Source SQLite database not found: {source_db}")
    backup_db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(str(source_db)) as src, sqlite3.connect(str(backup_db)) as dst:
        src.backup(dst)
    checksum = sha256_file(backup_db)
    return {
        "source": str(source_db),
        "backup": str(backup_db),
        "sha256": checksum,
    }


def restore_sqlite_database(backup_db: Path, target_db: Path, expected_sha256: str | None = None) -> None:
    """Verify optional checksum and restore a SQLite backup into a target path."""
    if not backup_db.exists():
        raise FileNotFoundError(f"Backup file not found: {backup_db}")
    if expected_sha256 is not None:
        actual = sha256_file(backup_db)
        if actual != expected_sha256:
            raise ValueError(f"Backup checksum mismatch: expected {expected_sha256}, got {actual}")
    target_db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(str(backup_db)) as src, sqlite3.connect(str(target_db)) as dst:
        src.backup(dst)


def build_pg_dump_command(*, database: str, user: str, host: str, port: int, output_file: str) -> list[str]:
    """Build a parameterized ``pg_dump`` custom-format command (credentials via PGPASSWORD env)."""
    return [
        "pg_dump",
        "--format=custom",
        "--no-owner",
        "--no-acl",
        f"--host={host}",
        f"--port={port}",
        f"--username={user}",
        f"--dbname={database}",
        f"--file={output_file}",
    ]


def build_pg_restore_command(*, database: str, user: str, host: str, port: int, backup_file: str) -> list[str]:
    """Build a parameterized ``pg_restore`` command for a disposable target database."""
    return [
        "pg_restore",
        "--no-owner",
        "--no-acl",
        "--exit-on-error",
        f"--host={host}",
        f"--port={port}",
        f"--username={user}",
        f"--dbname={database}",
        backup_file,
    ]
