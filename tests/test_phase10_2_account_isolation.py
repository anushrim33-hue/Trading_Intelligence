"""Phase 10.2 paper-account ownership and cross-user isolation tests."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def _login(client: TestClient, username: str, password: str) -> dict[str, str]:
    tok = client.post(
        "/api/v1/auth/login",
        json={"username": username, "password": password},
    ).json()["access_token"]
    return {"Authorization": f"Bearer {tok}"}


def test_cross_user_paper_account_access_blocked_and_admin_allowed(tmp_path: Path) -> None:
    db_file = tmp_path / "isolation.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
        enforce_user_auth=True,
        auth_secret_key="test-secret-key-at-least-32-bytes-long",
    )
    with TestClient(create_app(settings=settings)) as client:
        client.post(
            "/api/v1/auth/register",
            json={"username": "admin", "email": "admin@ex.com", "password": "Password!123"},
        )
        admin_hdr = _login(client, "admin", "Password!123")

        client.post(
            "/api/v1/auth/register",
            headers=admin_hdr,
            json={"username": "trader_a", "email": "a@ex.com", "password": "Password!123", "role": "PAPER_TRADER"},
        )
        client.post(
            "/api/v1/auth/register",
            headers=admin_hdr,
            json={"username": "trader_b", "email": "b@ex.com", "password": "Password!123", "role": "PAPER_TRADER"},
        )
        hdr_a = _login(client, "trader_a", "Password!123")
        hdr_b = _login(client, "trader_b", "Password!123")

        acct_a = client.post(
            "/api/v1/paper-trading/accounts",
            headers=hdr_a,
            json={"name": "Trader A Account", "track": "positional", "starting_capital": 500_000},
        ).json()["account"]["account_id"]

        # Trader B cannot see Trader A's account in list or access endpoints
        assert client.get("/api/v1/paper-trading/accounts", headers=hdr_b).json()["accounts"] == []
        assert client.get(f"/api/v1/paper-trading/accounts/{acct_a}/portfolio", headers=hdr_b).status_code == 403
        assert client.get(f"/api/v1/paper-trading/accounts/{acct_a}/ledger", headers=hdr_b).status_code == 403
        assert client.post(
            "/api/v1/paper-trading/orders",
            headers=hdr_b,
            json={"account_id": acct_a, "symbol": "INFY", "side": "BUY", "order_type": "LIMIT", "quantity": 1, "limit_price": 1000},
        ).status_code == 403

        # Owner & Admin can access
        assert client.get(f"/api/v1/paper-trading/accounts/{acct_a}/portfolio", headers=hdr_a).status_code == 200
        assert client.get(f"/api/v1/paper-trading/accounts/{acct_a}/portfolio", headers=admin_hdr).status_code == 200
