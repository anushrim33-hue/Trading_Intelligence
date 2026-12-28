# Backup and Recovery
- **SQLite (verified):** `backup_sqlite_database()` uses SQLite's native online backup API and records SHA-256 checksum; `restore_sqlite_database()` verifies checksum before restoring to a disposable path. Tested in `tests/test_phase10_3_backup_restore.py`.
- **PostgreSQL (command builders ready, live execution NOT RUN / BLOCKED):** Use `build_pg_dump_command()` (`pg_dump --format=custom`) and `build_pg_restore_command()` (`pg_restore --exit-on-error`) with `PGPASSWORD` passed via environment variable. Always test restores against a disposable database first.
