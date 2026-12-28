"""Phase 10.3 backup & restore verification (SQLite disposable DB + pg_dump/pg_restore commands)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.core.backup import (
    backup_sqlite_database,
    build_pg_dump_command,
    build_pg_restore_command,
    restore_sqlite_database,
)
from app.shared.auth import AuthService, UserRole
from app.shared.db.governance_repo import PersistentGovernanceService
from app.shared.paper_trading import PaperTradingService


def test_sqlite_backup_checksum_and_full_restore(tmp_path: Path) -> None:
    src = tmp_path / "source.sqlite"
    bak = tmp_path / "backup.sqlite"
    restored = tmp_path / "restored.sqlite"
    src_url = f"sqlite:///{src.as_posix()}"

    auth = AuthService(src_url, secret_key="s" * 36)
    u = auth.create_user(username="alice", email="alice@ex.com", password="Password!1", role=UserRole.PAPER_TRADER)
    paper = PaperTradingService(src_url)
    acct = paper.create_account(name="AliceAcct", track="positional", starting_capital=250_000.0, owner_id=u.user_id)
    paper.submit_order(account_id=acct.account_id, symbol="INFY", side="BUY", order_type="LIMIT", quantity=5, limit_price=1500.0)
    gov = PersistentGovernanceService(src_url)
    gov.register(
        model_id="mdl_bk",
        track="positional",
        model_name="BackupModel",
        dataset_version="v1",
        feature_version="f50",
        target_definition="20d",
        training_period="2019-2022",
        validation_period="2023",
    )

    meta = backup_sqlite_database(src, bak)
    assert bak.exists()
    with pytest.raises(ValueError, match="checksum mismatch"):
        restore_sqlite_database(bak, restored, expected_sha256="deadbeef")

    restore_sqlite_database(bak, restored, expected_sha256=meta["sha256"])
    restored_url = f"sqlite:///{restored.as_posix()}"
    assert len(AuthService(restored_url, secret_key="s" * 36).list_users()) == 1
    assert len(PaperTradingService(restored_url).list_accounts()) == 1
    assert len(PaperTradingService(restored_url).list_orders()) == 1
    assert len(PersistentGovernanceService(restored_url).list_models()) == 1


def test_postgres_backup_restore_command_builders() -> None:
    dump_cmd = build_pg_dump_command(database="tis", user="tis_user", host="127.0.0.1", port=5432, output_file="tis.dump")
    assert dump_cmd[0] == "pg_dump" and "--format=custom" in dump_cmd
    restore_cmd = build_pg_restore_command(database="tis_restore", user="tis_user", host="127.0.0.1", port=5432, backup_file="tis.dump")
    assert restore_cmd[0] == "pg_restore" and "--exit-on-error" in restore_cmd
