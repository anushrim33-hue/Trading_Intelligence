"""Phase 10.2 persistent model governance tests (survives restart, blocks dupes & self-approval)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    db_file = tmp_path / "gov_persist.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
    )
    return TestClient(create_app(settings=settings))


def test_governance_manifest_persists_across_restart_and_blocks_duplicates(tmp_path: Path) -> None:
    with _make_client(tmp_path) as c1:
        reg = c1.post(
            "/api/v1/governance/models",
            json={
                "model_id": "mdl_persisted_01",
                "track": "positional",
                "model_name": "LightGBM v1",
                "model_type": "lgbm_reg",
                "model_version": "v1.0",
                "dataset_version": "ds_2025",
                "feature_version": "f50_v2",
                "target_definition": "t+1 to t+21 excess return",
                "training_period": "2018-2022",
                "validation_period": "2023-2024",
                "metrics": {"ic": 0.045},
            },
        )
        assert reg.status_code == 201

        # Duplicate (model_type, model_version, track) blocked
        dup = c1.post(
            "/api/v1/governance/models",
            json={
                "model_id": "mdl_persisted_02",
                "track": "positional",
                "model_name": "LightGBM v1 dup",
                "model_type": "lgbm_reg",
                "model_version": "v1.0",
                "dataset_version": "ds_2025",
                "feature_version": "f50_v2",
                "target_definition": "t+1 to t+21 excess return",
                "training_period": "2018-2022",
                "validation_period": "2023-2024",
            },
        )
        assert dup.status_code == 400

        # Invalid jump RESEARCH -> APPROVED_FOR_PAPER_TRADING blocked
        bad = c1.post(
            "/api/v1/governance/models/mdl_persisted_01/transition",
            json={
                "target_state": "APPROVED_FOR_PAPER_TRADING",
                "approver": "Reviewer",
                "rationale": "Cannot skip validation stages.",
            },
        )
        assert bad.status_code == 400

        # Valid step RESEARCH -> DEVELOPMENT
        ok = c1.post(
            "/api/v1/governance/models/mdl_persisted_01/transition",
            json={
                "target_state": "DEVELOPMENT",
                "approver": "Reviewer",
                "rationale": "Accepted into development stage.",
            },
        )
        assert ok.status_code == 200

    # Restart app on same SQLite file: full manifest & state persist!
    with _make_client(tmp_path) as c2:
        listed = c2.get("/api/v1/governance/models").json()
        assert listed["persistence"] == "database"
        assert listed["total_models"] == 1
        m = listed["models"][0]
        assert m["model_id"] == "mdl_persisted_01"
        assert m["state"] == "DEVELOPMENT"
        assert len(m["audit_history"]) == 2
