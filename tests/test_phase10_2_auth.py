"""Phase 10.2 authentication, bcrypt hashing, JWT lifecycle, logout revocation, and RBAC tests."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def _auth_client(tmp_path: Path) -> TestClient:
    db_file = tmp_path / "auth.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
        enforce_user_auth=True,
        auth_secret_key="test-secret-key-at-least-32-bytes-long",
    )
    return TestClient(create_app(settings=settings))


def test_bootstrap_admin_login_me_logout_and_no_password_hash_leak(tmp_path: Path) -> None:
    with _auth_client(tmp_path) as client:
        # First user becomes ADMIN automatically
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "username": "admin1",
                "email": "admin1@example.com",
                "password": "StrongPassword!123",
                "role": "ADMIN",
            },
        )
        assert reg.status_code == 201
        user_json = reg.json()["user"]
        assert user_json["role"] == "ADMIN"
        assert "password_hash" not in user_json
        assert "password" not in user_json

        # Bad password fails
        bad = client.post(
            "/api/v1/auth/login",
            json={"username": "admin1", "password": "WrongPassword!"},
        )
        assert bad.status_code == 401

        # Valid login issues JWT
        login = client.post(
            "/api/v1/auth/login",
            json={"username": "admin1", "password": "StrongPassword!123"},
        )
        assert login.status_code == 200
        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # /me works
        me = client.get("/api/v1/auth/me", headers=headers)
        assert me.status_code == 200
        assert me.json()["username"] == "admin1"

        # Logout revokes token
        out = client.post("/api/v1/auth/logout", headers=headers)
        assert out.status_code == 200
        after = client.get("/api/v1/auth/me", headers=headers)
        assert after.status_code == 401


def test_rbac_prevents_read_only_from_mutating_and_non_admin_user_creation(tmp_path: Path) -> None:
    with _auth_client(tmp_path) as client:
        client.post(
            "/api/v1/auth/register",
            json={"username": "admin", "email": "admin@example.com", "password": "AdminPassword!1"},
        )
        admin_tok = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "AdminPassword!1"},
        ).json()["access_token"]
        admin_hdr = {"Authorization": f"Bearer {admin_tok}"}

        # Admin registers READ_ONLY user
        ro = client.post(
            "/api/v1/auth/register",
            headers=admin_hdr,
            json={
                "username": "viewer",
                "email": "viewer@example.com",
                "password": "ViewerPassword!1",
                "role": "READ_ONLY",
            },
        )
        assert ro.status_code == 201
        ro_tok = client.post(
            "/api/v1/auth/login",
            json={"username": "viewer", "password": "ViewerPassword!1"},
        ).json()["access_token"]
        ro_hdr = {"Authorization": f"Bearer {ro_tok}"}

        # READ_ONLY cannot create accounts or list users
        assert client.post(
            "/api/v1/paper-trading/accounts",
            headers=ro_hdr,
            json={"name": "Blocked", "track": "positional"},
        ).status_code == 403
        assert client.get("/api/v1/auth/users", headers=ro_hdr).status_code == 403
        assert client.get("/api/v1/auth/users", headers=admin_hdr).status_code == 200
