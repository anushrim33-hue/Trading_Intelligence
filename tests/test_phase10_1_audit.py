"""Phase 10.1 independent audit regression tests: risk bypasses, reservations, accounting, security, persistence."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def _make_client(tmp_path: Path, api_auth_key: str | None = None) -> TestClient:
    db_file = tmp_path / "p10_1_audit.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
        data_dir=tmp_path / "data",
        api_auth_key=api_auth_key,
    )
    return TestClient(create_app(settings=settings))


def test_market_buy_without_reference_price_fails_closed(tmp_path: Path) -> None:
    with _make_client(tmp_path) as client:
        acct_id = client.post(
            "/api/v1/paper-trading/accounts",
            json={"name": "Guard", "track": "positional", "starting_capital": 500_000.0},
        ).json()["account"]["account_id"]

        resp = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "INFY",
                "side": "BUY",
                "order_type": "MARKET",
                "quantity": 100,
            },
        )
        assert resp.status_code == 201
        order = resp.json()["order"]
        assert order["status"] == "REJECTED"
        assert "reference_price" in order["rejection_reason"]

        # Rejected order does not alter cash or ledger
        ledger = client.get(f"/api/v1/paper-trading/accounts/{acct_id}/ledger").json()["entries"]
        assert len(ledger) == 1
        assert ledger[0]["balance_after"] == 500_000.0


def test_open_buy_reservation_prevents_overspending_cash(tmp_path: Path) -> None:
    with _make_client(tmp_path) as client:
        acct_id = client.post(
            "/api/v1/paper-trading/accounts",
            json={
                "name": "CashReserve",
                "track": "positional",
                "starting_capital": 100_000.0,
                "max_order_notional": 100_000.0,
                "max_position_weight": 1.0,
                "max_gross_exposure": 1.0,
            },
        ).json()["account"]["account_id"]

        o1 = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "TCS",
                "side": "BUY",
                "order_type": "LIMIT",
                "quantity": 20,
                "limit_price": 3000.0,  # 60,000 + costs
            },
        ).json()["order"]
        assert o1["status"] == "OPEN"

        # Second BUY would exceed remaining unreserved ~40,000 cash
        o2 = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "INFY",
                "side": "BUY",
                "order_type": "LIMIT",
                "quantity": 50,
                "limit_price": 1000.0,  # 50,000
            },
        ).json()["order"]
        assert o2["status"] == "REJECTED"
        assert "reserved=" in o2["rejection_reason"]


def test_open_sell_reservation_prevents_overselling_long_only(tmp_path: Path) -> None:
    with _make_client(tmp_path) as client:
        acct_id = client.post(
            "/api/v1/paper-trading/accounts",
            json={
                "name": "SellReserve",
                "track": "positional",
                "starting_capital": 500_000.0,
                "max_order_notional": 200_000.0,
                "max_position_weight": 0.50,
            },
        ).json()["account"]["account_id"]

        buy_id = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "HDFCBANK",
                "side": "BUY",
                "order_type": "LIMIT",
                "quantity": 10,
                "limit_price": 1500.0,
            },
        ).json()["order"]["order_id"]
        client.post(
            f"/api/v1/paper-trading/orders/{buy_id}/fill",
            json={"fill_quantity": 10, "fill_price": 1500.0},
        )

        # First open SELL reserves 7 of 10 shares
        s1 = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "HDFCBANK",
                "side": "SELL",
                "order_type": "LIMIT",
                "quantity": 7,
                "limit_price": 1600.0,
            },
        ).json()["order"]
        assert s1["status"] == "OPEN"

        # Second open SELL for 5 exceeds available 3 shares
        s2 = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "HDFCBANK",
                "side": "SELL",
                "order_type": "LIMIT",
                "quantity": 5,
                "limit_price": 1600.0,
            },
        ).json()["order"]
        assert s2["status"] == "REJECTED"
        assert "reserved_open_sells=7" in s2["rejection_reason"]


def test_max_gross_exposure_is_enforced(tmp_path: Path) -> None:
    with _make_client(tmp_path) as client:
        acct_id = client.post(
            "/api/v1/paper-trading/accounts",
            json={
                "name": "GrossCap",
                "track": "positional",
                "starting_capital": 100_000.0,
                "max_order_notional": 100_000.0,
                "max_position_weight": 0.90,
                "max_gross_exposure": 0.50,
            },
        ).json()["account"]["account_id"]

        blocked = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "SBIN",
                "side": "BUY",
                "order_type": "LIMIT",
                "quantity": 100,
                "limit_price": 600.0,  # 60% > 50% gross cap
            },
        ).json()["order"]
        assert blocked["status"] == "REJECTED"
        assert "max_gross_exposure" in blocked["rejection_reason"]


def test_multi_fill_weighted_avg_and_equity_reconciliation(tmp_path: Path) -> None:
    with _make_client(tmp_path) as client:
        start = 500_000.0
        acct_id = client.post(
            "/api/v1/paper-trading/accounts",
            json={
                "name": "Recon",
                "track": "positional",
                "starting_capital": start,
                "max_order_notional": 250_000.0,
                "max_position_weight": 0.60,
            },
        ).json()["account"]["account_id"]

        buy_id = client.post(
            "/api/v1/paper-trading/orders",
            json={
                "account_id": acct_id,
                "symbol": "LT",
                "side": "BUY",
                "order_type": "LIMIT",
                "quantity": 20,
                "limit_price": 3000.0,
            },
        ).json()["order"]["order_id"]
        c1 = client.post(
            f"/api/v1/paper-trading/orders/{buy_id}/fill",
            json={"fill_quantity": 5, "fill_price": 2800.0},
        ).json()["fill"]["total_cost"]
        c2 = client.post(
            f"/api/v1/paper-trading/orders/{buy_id}/fill",
            json={"fill_quantity": 15, "fill_price": 3000.0},
        ).json()["fill"]["total_cost"]

        expected_avg = (5 * 2800.0 + 15 * 3000.0) / 20.0
        port = client.get(f"/api/v1/paper-trading/accounts/{acct_id}/portfolio").json()["portfolio"]
        assert abs(port["positions"][0]["avg_entry_price"] - expected_avg) < 0.001

        # Exact accounting identity: equity = starting_capital + realized + unrealized - buy_costs
        reconciled = start + port["realized_pnl"] + port["unrealized_pnl"] - (c1 + c2)
        assert abs(port["equity"] - reconciled) < 0.05


def test_wrong_api_key_rejected_across_mutating_routes(tmp_path: Path) -> None:
    with _make_client(tmp_path, api_auth_key="top-secret") as client:
        bad = {"X-API-Key": "wrong-key"}
        assert client.get("/api/v1/health").status_code == 200
        assert client.post("/api/v1/paper-trading/accounts", json={"name": "X", "track": "positional"}, headers=bad).status_code == 401
        assert client.post("/api/v1/experiments", json={"name": "E", "track": "positional", "model_name": "M"}, headers=bad).status_code == 401
        assert client.post("/api/v1/backtests", json={"strategy_id": "S", "track": "positional"}, headers=bad).status_code == 401
        assert client.post("/api/v1/settings/preferences", json={"key": "k", "value": "v"}, headers=bad).status_code == 401


def test_paper_trading_persists_across_app_restart(tmp_path: Path) -> None:
    with _make_client(tmp_path) as client1:
        acct_id = client1.post(
            "/api/v1/paper-trading/accounts",
            json={"name": "PersistCheck", "track": "positional", "starting_capital": 300_000.0},
        ).json()["account"]["account_id"]
        client1.post(
            "/api/v1/governance/models",
            json={
                "model_id": "mdl_persist",
                "track": "positional",
                "model_name": "TestModel",
                "dataset_version": "v1",
                "feature_version": "f50",
                "target_definition": "20d",
                "training_period": "2018-2022",
                "validation_period": "2023",
            },
        )

    # Fresh app instance pointing at same SQLite file
    with _make_client(tmp_path) as client2:
        accounts = client2.get("/api/v1/paper-trading/accounts").json()["accounts"]
        assert any(a["account_id"] == acct_id for a in accounts)
        gov = client2.get("/api/v1/governance/models").json()
        # Audit decision persisted in DB
        assert any(d["model_id"] == "mdl_persist" for d in gov["persisted_decisions"])
        # Phase 10.2: governance manifests now persist across restarts!
        assert gov["total_models"] == 1
