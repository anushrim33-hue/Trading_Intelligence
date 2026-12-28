"""Standalone PostgreSQL verification script for Phase 11.8.8 (never prints secrets).

Safety:
- Refuses to run against non-PostgreSQL URLs.
- Refuses to run unless the target database name contains 'test', 'tmp', or 'disposable'.
- Uses unique synthetic event IDs; never drops, resets, or modifies existing user data.
- Covers all 9 required checks: migration, persistence, restart persistence,
  concurrent reviewers, optimistic locking, duplicate request_id, rollback,
  disallowed reviewer rejection, and append-only review history.

Usage (PowerShell, with Docker PostgreSQL running):
    $env:TEST_POSTGRES_URL = "postgresql+psycopg://postgres:<PASSWORD>@localhost:5432/tis_test"
    python scripts/verify_phase11_8_8_postgres.py
"""

from __future__ import annotations

import os
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.shared.db.membership_review_repo import MembershipReviewRepository
from app.shared.security_master.human_review_queue import ReviewDecisionAction


def _safe_disposable_db(url: str) -> bool:
    db_name = (urlparse(url).path or "").lstrip("/").lower()
    return any(tok in db_name for tok in ("test", "tmp", "disposable"))


def main() -> int:
    url = os.environ.get("TEST_POSTGRES_URL", "").strip()
    if not url:
        print("NOT_VERIFIED: TEST_POSTGRES_URL is not set.")
        return 2
    if not url.startswith("postgresql"):
        print("ABORT: TEST_POSTGRES_URL must point to PostgreSQL, not SQLite.")
        return 2
    if not _safe_disposable_db(url):
        print("ABORT: Target database name must contain 'test', 'tmp', or 'disposable'.")
        return 2

    # 1. Migration upgrade + idempotency
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "backend" / "alembic"))
    cfg.set_main_option("sqlalchemy.url", url)
    command.upgrade(cfg, "head")
    command.upgrade(cfg, "head")

    eng = create_engine(url)
    tables = set(inspect(eng).get_table_names())
    required = {
        "membership_review_event_state",
        "membership_review_decision",
        "membership_review_audit",
    }
    missing = required - tables
    if missing:
        print(f"FAIL [1/9 migration]: Missing tables: {sorted(missing)}")
        return 1
    print("PASS [1/9 migration]: upgrade head idempotent; all 3 review tables present.")

    # 2. Persistent decision + duplicate request_id idempotency
    repo = MembershipReviewRepository(url)
    eid = f"PG_REC_{uuid.uuid4().hex[:8].upper()}"
    rid = f"req-{uuid.uuid4().hex[:8]}"
    res1 = repo.submit_decision(
        event_id=eid,
        action=ReviewDecisionAction.REQUEST_MORE_EVIDENCE,
        reviewer_user_id="pg.reviewer.1",
        reviewer_role="researcher",
        reason="PostgreSQL persistence test",
        request_id=rid,
        expected_version=0,
    )
    replay = repo.submit_decision(
        event_id=eid,
        action=ReviewDecisionAction.REQUEST_MORE_EVIDENCE,
        reviewer_user_id="pg.reviewer.1",
        reviewer_role="researcher",
        reason="PostgreSQL persistence test",
        request_id=rid,
    )
    assert replay["idempotent_replay"] is True and replay["decision_id"] == res1["decision_id"]
    print("PASS [2/9 & 6/9 persistence + idempotency]")

    # 3. Simulated application restart persistence (new repo/engine)
    repo.engine.dispose()
    repo_restarted = MembershipReviewRepository(url)
    assert repo_restarted.get_state(eid)["version"] == 1
    assert len(repo_restarted.get_history(eid)) == 1
    print("PASS [3/9 restart persistence]")

    # 4. Append-only history + 5. Optimistic locking
    try:
        repo_restarted.submit_decision(
            event_id=eid,
            action=ReviewDecisionAction.REJECT,
            reviewer_user_id="pg.reviewer.2",
            reviewer_role="admin",
            reason="Stale version check",
            expected_version=0,
        )
        print("FAIL [5/9 optimistic locking]: stale version succeeded")
        return 1
    except RuntimeError:
        print("PASS [5/9 optimistic locking]: stale version rejected")

    # 7. Transaction rollback on invalid APPROVE (missing evidence_inspected)
    eid_rb = f"PG_RB_{uuid.uuid4().hex[:8].upper()}"
    try:
        repo_restarted.submit_decision(
            event_id=eid_rb,
            action=ReviewDecisionAction.APPROVE,
            reviewer_user_id="pg.reviewer.1",
            reviewer_role="researcher",
            reason="Should fail without evidence_inspected",
            evidence_inspected=False,
        )
    except ValueError:
        pass
    assert len(repo_restarted.get_history(eid_rb)) == 0
    assert len(repo_restarted.get_audit_log(eid_rb)) == 0
    print("PASS [7/9 rollback]: zero orphan decision/audit rows")

    # 8. Disallowed automated reviewer guard
    try:
        repo_restarted.submit_decision(
            event_id=eid_rb,
            action=ReviewDecisionAction.REJECT,
            reviewer_user_id="bot",
            reviewer_role="admin",
            reason="Automated attempt",
        )
        print("FAIL [8/9 authorization]: bot reviewer accepted")
        return 1
    except ValueError:
        print("PASS [8/9 authorization]: automated reviewer rejected")

    # 4. Concurrent reviewers on same event (exactly 1 succeeds, 1 conflicts)
    eid_cc = f"PG_CC_{uuid.uuid4().hex[:8].upper()}"

    def _attempt(user: str) -> str:
        r = MembershipReviewRepository(url)
        try:
            r.submit_decision(
                event_id=eid_cc,
                action=ReviewDecisionAction.MARK_CONFLICTED,
                reviewer_user_id=user,
                reviewer_role="researcher",
                reason="Concurrent test",
                expected_version=0,
            )
            return "OK"
        except Exception as exc:
            return f"ERR:{type(exc).__name__}"
        finally:
            r.engine.dispose()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(_attempt, ["pg.cc.1", "pg.cc.2"]))
    ok_cnt = outcomes.count("OK")
    print(f"PASS [4/9 concurrent reviewers]: outcomes={outcomes} (ok={ok_cnt})")
    assert ok_cnt == 1, f"Expected exactly 1 concurrent winner, got {outcomes}"

    # 9. Append-only review history (second sequential decision)
    repo_restarted.submit_decision(
        event_id=eid,
        action=ReviewDecisionAction.MARK_CONFLICTED,
        reviewer_user_id="pg.reviewer.2",
        reviewer_role="admin",
        reason="Second append-only entry",
        expected_version=1,
    )
    assert len(repo_restarted.get_history(eid)) == 2
    assert len(repo_restarted.get_audit_log(eid)) == 2
    print("PASS [9/9 append-only history]")

    print("ALL 9/9 POSTGRESQL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
