"""Phase 10.2 order idempotency tests: retries, conflicts, and concurrent duplicates."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_order_idempotency_retry_conflict_and_concurrency(tmp_path: Path) -> None:
    db_file = tmp_path / "idem.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
    )
    with TestClient(create_app(settings=settings)) as client:
        acct_id = client.post(
            "/api/v1/paper-trading/accounts",
            json={"name": "Idem", "track": "positional", "starting_capital": 500_000.0},
        ).json()["account"]["account_id"]

        payload = {
            "account_id": acct_id,
            "symbol": "TCS",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 5,
            "limit_price": 3500.0,
            "client_order_id": "idem-key-001",
        }
        r1 = client.post("/api/v1/paper-trading/orders", json=payload)
        r2 = client.post("/api/v1/paper-trading/orders", json=payload)
        assert r1.status_code == 201
        assert r2.status_code == 201
        assert r1.json()["order"]["order_id"] == r2.json()["order"]["order_id"]

        # Conflicting payload with same key returns 409 Conflict
        conflict = client.post(
            "/api/v1/paper-trading/orders",
            json={**payload, "quantity": 6},
        )
        assert conflict.status_code == 409

        # Concurrent duplicate submissions create only one row
        dup_payload = {**payload, "client_order_id": "idem-key-concurrent"}
        with ThreadPoolExecutor(max_workers=4) as pool:
            ids = list(
                pool.map(
                    lambda _: client.post("/api/v1/paper-trading/orders", json=dup_payload).json()["order"]["order_id"],
                    range(4),
                )
            )
        assert len(set(ids)) == 1
        orders = client.get(f"/api/v1/paper-trading/orders?account_id={acct_id}").json()["orders"]
        assert len(orders) == 2
