"""Phase 11.10 Part B — Human Review Enablement & Practice Sandbox Isolation Tests."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.routes.reviewer_enablement import (
    _require_authenticated_learner,
    get_practice_repo,
)
from app.core.config import Settings
from app.main import create_app
from app.shared.auth import TokenPayload, UserRole
from app.shared.security_master.reviewer_enablement import (
    DEFAULT_PRACTICE_DB_PATH,
    PracticeClassification,
    PracticeRepository,
    list_practice_cases_public,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
PROD_DB = REPO_ROOT / "data" / "workspace" / "tis_workspace.sqlite"


def test_practice_cases_hide_reference_answers_before_submission() -> None:
    cases = list_practice_cases_public()
    assert len(cases) == 5
    for c in cases:
        assert "reference_classification" not in c
        assert "explanation" not in c
        assert c["label"] == "PRACTICE DATA — NOT PRODUCTION EVIDENCE"


def test_practice_db_isolated_from_production_workspace_db() -> None:
    assert DEFAULT_PRACTICE_DB_PATH.name == "practice_sandbox.sqlite"
    assert DEFAULT_PRACTICE_DB_PATH.resolve() != PROD_DB.resolve()


def test_practice_repository_all_classifications_validation_and_append_only(tmp_path: Path) -> None:
    repo = PracticeRepository(db_path=tmp_path / "isolated_practice.sqlite")

    # Rationale validation
    with pytest.raises(ValueError, match="10 characters"):
        repo.submit_practice_decision(
            case_id="PRAC_CASE_01_CLEAR_ADDITION",
            learner_user_id="learner_1",
            selected_classification=PracticeClassification.SUPPORTED,
            rationale="too short",
            evidence_refs_inspected=["PRAC_DOC_01A"],
        )

    # Evidence ref validation
    with pytest.raises(ValueError, match="evidence reference"):
        repo.submit_practice_decision(
            case_id="PRAC_CASE_01_CLEAR_ADDITION",
            learner_user_id="learner_1",
            selected_classification=PracticeClassification.SUPPORTED,
            rationale="Clear addition supported by both primary and supporting docs.",
            evidence_refs_inspected=[],
        )

    # Match feedback
    s1 = repo.submit_practice_decision(
        case_id="PRAC_CASE_01_CLEAR_ADDITION",
        learner_user_id="learner_1",
        selected_classification=PracticeClassification.SUPPORTED,
        rationale="Primary press release and post-effective record match completely.",
        evidence_refs_inspected=["PRAC_DOC_01A", "PRAC_DOC_01B"],
    )
    assert s1["is_match"] is True
    assert s1["namespace"] == "PRACTICE_SANDBOX_ONLY"
    assert s1["submission_id"].startswith("PRAC_")

    # Mismatch feedback + append-only check
    s2 = repo.submit_practice_decision(
        case_id="PRAC_CASE_04_CONFLICTING_DATES",
        learner_user_id="learner_1",
        selected_classification=PracticeClassification.CONTRADICTED,
        rationale="The two official notices give different effective dates without explanation.",
        evidence_refs_inspected=["PRAC_DOC_04A", "PRAC_DOC_04B"],
    )
    assert s2["is_match"] is False
    assert s2["reference_classification"] == "CONFLICTING_EVIDENCE"

    hist = repo.list_history(learner_user_id="learner_1")
    assert len(hist) == 2
    assert {h["submission_id"] for h in hist} == {s1["submission_id"], s2["submission_id"]}
    repo.engine.dispose()


def test_practice_api_enforces_jwt_and_leaves_production_db_untouched(tmp_path: Path) -> None:
    before_con = sqlite3.connect(f"file:{PROD_DB.as_posix()}?mode=ro", uri=True)
    before_rev = before_con.execute("SELECT version_num FROM alembic_version").fetchall()
    before_ca_q = before_con.execute("SELECT COUNT(*) FROM ca_investigation_queue").fetchone()[0]
    before_m_dec = before_con.execute("SELECT COUNT(*) FROM membership_review_decision").fetchone()[0]
    before_con.close()

    settings = Settings(app_env="test", enforce_user_auth=True, auth_secret_key="test-secret-key-at-least-32-chars-long!!")
    test_app = create_app(settings)
    iso_repo = PracticeRepository(db_path=tmp_path / "api_practice.sqlite")
    test_app.dependency_overrides[get_practice_repo] = lambda: iso_repo
    c = TestClient(test_app)

    # Public read routes work and hide answers
    assert c.get("/api/v1/practice/lessons").json()["total"] == 4
    assert c.get("/api/v1/practice/evidence-guide").json()["total"] == 6
    cases = c.get("/api/v1/practice/cases").json()["items"]
    assert len(cases) == 5
    assert all("reference_classification" not in x for x in cases)

    # Unauthenticated submit MUST return 401
    r_unauth = c.post(
        "/api/v1/practice/cases/PRAC_CASE_03_INCOMPLETE_ISIN/submit",
        json={
            "selected_classification": "INSUFFICIENT_EVIDENCE",
            "rationale": "Missing official corporate action circular for ISIN transition.",
            "evidence_refs_inspected": ["PRAC_DOC_03A"],
        },
    )
    assert r_unauth.status_code == 401

    # Authenticated submit succeeds into isolated practice DB only
    test_app.dependency_overrides[_require_authenticated_learner] = lambda: TokenPayload(
        user_id="learner_qa",
        username="learner_qa",
        role=UserRole.RESEARCHER,
        jti="test-jti-001",
        exp=9999999999,
        iat=1700000000,
    )
    r_ok = c.post(
        "/api/v1/practice/cases/PRAC_CASE_03_INCOMPLETE_ISIN/submit",
        json={
            "selected_classification": "INSUFFICIENT_EVIDENCE",
            "rationale": "Missing official corporate action circular for ISIN transition.",
            "evidence_refs_inspected": ["PRAC_DOC_03A", "PRAC_DOC_03B"],
        },
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["is_match"] is True
    iso_repo.engine.dispose()

    # Verify production DB untouched
    after_con = sqlite3.connect(f"file:{PROD_DB.as_posix()}?mode=ro", uri=True)
    assert after_con.execute("SELECT version_num FROM alembic_version").fetchall() == before_rev == [("0004_phase11_10_ca_queue",)]
    assert after_con.execute("SELECT COUNT(*) FROM ca_investigation_queue").fetchone()[0] == before_ca_q == 41
    assert after_con.execute("SELECT COUNT(*) FROM membership_review_decision").fetchone()[0] == before_m_dec == 0
    after_con.close()


def test_sec1_history_requires_auth_and_isolates_learners(tmp_path: Path) -> None:
    from app.core.security import get_optional_user

    settings = Settings(app_env="test", enforce_user_auth=True, auth_secret_key="test-secret-key-at-least-32-chars-long!!")
    test_app = create_app(settings)
    iso_repo = PracticeRepository(db_path=tmp_path / "iso_sec1.sqlite")
    test_app.dependency_overrides[get_practice_repo] = lambda: iso_repo
    c = TestClient(test_app)

    # SEC-1: Unauthenticated history MUST return 401
    assert c.get("/api/v1/practice/history").status_code == 401

    # SEC-2: READ_ONLY role attempting submit MUST return 403
    test_app.dependency_overrides[get_optional_user] = lambda: TokenPayload(
        user_id="viewer_1", username="viewer_1", role=UserRole.READ_ONLY, jti="j-v", exp=9999999999, iat=1700000000
    )
    r_viewer = c.post(
        "/api/v1/practice/cases/PRAC_CASE_01_CLEAR_ADDITION/submit",
        json={
            "selected_classification": "SUPPORTED",
            "rationale": "Attempting submission with viewer role should fail.",
            "evidence_refs_inspected": ["PRAC_DOC_01A"],
        },
    )
    assert r_viewer.status_code == 403

    # Learner A (RESEARCHER) submits Case 1
    test_app.dependency_overrides[get_optional_user] = lambda: TokenPayload(
        user_id="learner_a", username="learner_a", role=UserRole.RESEARCHER, jti="j-a", exp=9999999999, iat=1700000000
    )
    r_a = c.post(
        "/api/v1/practice/cases/PRAC_CASE_01_CLEAR_ADDITION/submit",
        json={
            "selected_classification": "SUPPORTED",
            "rationale": "Learner A rationale citing official notice and bhavcopy.",
            "evidence_refs_inspected": ["PRAC_DOC_01A"],
        },
    )
    assert r_a.status_code == 200

    # Unknown case -> 404; short rationale -> 422
    assert c.post(
        "/api/v1/practice/cases/PRAC_DOES_NOT_EXIST/submit",
        json={"selected_classification": "SUPPORTED", "rationale": "Valid rationale length check.", "evidence_refs_inspected": ["X"]},
    ).status_code == 404
    assert c.post(
        "/api/v1/practice/cases/PRAC_CASE_01_CLEAR_ADDITION/submit",
        json={"selected_classification": "SUPPORTED", "rationale": "short", "evidence_refs_inspected": ["X"]},
    ).status_code == 422

    # Learner B (ADMIN) submits Case 4
    test_app.dependency_overrides[get_optional_user] = lambda: TokenPayload(
        user_id="learner_b", username="learner_b", role=UserRole.ADMIN, jti="j-b", exp=9999999999, iat=1700000000
    )
    r_b = c.post(
        "/api/v1/practice/cases/PRAC_CASE_04_CONFLICTING_DATES/submit",
        json={
            "selected_classification": "CONFLICTING_EVIDENCE",
            "rationale": "Learner B sees two conflicting official effective dates.",
            "evidence_refs_inspected": ["PRAC_DOC_04A", "PRAC_DOC_04B"],
        },
    )
    assert r_b.status_code == 200

    # Learner B ONLY sees Learner B's submission
    hist_b = c.get("/api/v1/practice/history").json()
    assert hist_b["total"] == 1
    assert hist_b["items"][0]["learner_user_id"] == "learner_b"
    assert hist_b["items"][0]["case_id"] == "PRAC_CASE_04_CONFLICTING_DATES"

    # Learner A ONLY sees Learner A's submission
    test_app.dependency_overrides[get_optional_user] = lambda: TokenPayload(
        user_id="learner_a", username="learner_a", role=UserRole.RESEARCHER, jti="j-a2", exp=9999999999, iat=1700000000
    )
    hist_a = c.get("/api/v1/practice/history").json()
    assert hist_a["total"] == 1
    assert hist_a["items"][0]["learner_user_id"] == "learner_a"
    assert hist_a["items"][0]["case_id"] == "PRAC_CASE_01_CLEAR_ADDITION"

    # Append-only: no PUT/PATCH/DELETE endpoints exist
    assert c.delete("/api/v1/practice/history").status_code == 405
    assert c.put("/api/v1/practice/history").status_code == 405
    iso_repo.engine.dispose()
