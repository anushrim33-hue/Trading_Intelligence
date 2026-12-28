"""Phase 10 integration tests: Dashboard API, Paper Trading, Governance, and Security."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture()
def p10_client(tmp_path: Path) -> TestClient:
    db_file = tmp_path / "phase10_test.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
        data_dir=tmp_path / "data",
    )
    app = create_app(settings=settings)
    with TestClient(app) as client:
        yield client


def test_dashboard_overview_and_unavailable_market_data(p10_client: TestClient) -> None:
    resp = p10_client.get("/api/v1/dashboard/overview")
    assert resp.status_code == 200
    body = resp.json()
    assert body["live_trading_enabled"] is False
    assert body["broker_adapter"] == "none"
    assert body["market_overview"]["feed_status"] == "DATA UNAVAILABLE / NOT CONNECTED"
    assert body["market_overview"]["benchmarks"]["NIFTY_50"] is None
    assert body["intelligence_overview"]["positional_factors_registered"] == 50
    assert body["intelligence_overview"]["intraday_factors_registered"] == 50
    assert body["intelligence_overview"]["positional_strategies_registered"] == 7
    assert body["intelligence_overview"]["pattern_detectors_registered"] == 8
    assert body["model_overview"]["auto_approval_enabled"] is False


def test_factor_laboratory_preserves_track_isolation_and_f35_caveat(p10_client: TestClient) -> None:
    pos = p10_client.get("/api/v1/factors/positional").json()
    assert pos["track"] == "positional"
    assert pos["total_factors"] == 50
    assert abs(sum(pos["category_weights"].values()) - 100.0) < 0.05
    f35 = next(f for f in pos["factors"] if f["factor_id"] == "F35")
    assert "put-call parity" in (f35["caveat"] or "").lower()

    intra = p10_client.get("/api/v1/factors/intraday").json()
    assert intra["track"] == "intraday"
    assert intra["total_factors"] == 50
    assert abs(sum(intra["category_weights"].values()) - 100.0) < 0.05
    assert all(f["factor_id"].startswith("I") for f in intra["factors"])


def test_strategies_and_patterns_endpoints(p10_client: TestClient) -> None:
    strats = p10_client.get("/api/v1/strategies").json()
    assert len(strats["positional"]) == 7

    pats = p10_client.get("/api/v1/patterns").json()
    assert pats["total_patterns"] == 8
    assert pats["live_detection_status"] == "DATA UNAVAILABLE / NOT CONNECTED"


def test_paper_trading_full_lifecycle_partial_fills_and_reconciliation(
    p10_client: TestClient,
) -> None:
    acct_resp = p10_client.post(
        "/api/v1/paper-trading/accounts",
        json={
            "name": "Alpha Paper",
            "track": "positional",
            "starting_capital": 1_000_000.0,
            "max_position_weight": 0.25,
            "max_order_notional": 200_000.0,
        },
    )
    assert acct_resp.status_code == 201
    acct_id = acct_resp.json()["account"]["account_id"]

    # BUY 20 @ limit 1000
    buy_resp = p10_client.post(
        "/api/v1/paper-trading/orders",
        json={
            "account_id": acct_id,
            "symbol": "INFY",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 20,
            "limit_price": 1000.0,
        },
    )
    assert buy_resp.status_code == 201
    buy_order = buy_resp.json()["order"]
    assert buy_order["status"] == "OPEN"

    # Reject BUY fill above limit price
    bad_fill = p10_client.post(
        f"/api/v1/paper-trading/orders/{buy_order['order_id']}/fill",
        json={"fill_quantity": 5, "fill_price": 1010.0},
    )
    assert bad_fill.status_code == 400

    # Partial fill 1: 8 @ 995
    f1 = p10_client.post(
        f"/api/v1/paper-trading/orders/{buy_order['order_id']}/fill",
        json={"fill_quantity": 8, "fill_price": 995.0},
    )
    assert f1.status_code == 200
    cost1 = f1.json()["fill"]["total_cost"]

    # Partial fill 2: 12 @ 1000
    f2 = p10_client.post(
        f"/api/v1/paper-trading/orders/{buy_order['order_id']}/fill",
        json={"fill_quantity": 12, "fill_price": 1000.0},
    )
    assert f2.status_code == 200
    cost2 = f2.json()["fill"]["total_cost"]

    # Extra fill on terminal FILLED order rejected
    over_fill = p10_client.post(
        f"/api/v1/paper-trading/orders/{buy_order['order_id']}/fill",
        json={"fill_quantity": 1, "fill_price": 990.0},
    )
    assert over_fill.status_code == 400

    # Check cash reconciliation after BUY fills
    port = p10_client.get(f"/api/v1/paper-trading/accounts/{acct_id}/portfolio").json()["portfolio"]
    expected_cash = round(1_000_000.0 - (8 * 995.0 + cost1) - (12 * 1000.0 + cost2), 4)
    assert abs(port["cash_balance"] - expected_cash) < 0.01
    assert port["open_positions_count"] == 1
    assert port["positions"][0]["quantity"] == 20

    # Mark price update -> unrealized P&L
    mp = p10_client.post(
        f"/api/v1/paper-trading/accounts/{acct_id}/mark-price",
        json={"symbol": "INFY", "mark_price": 1050.0},
    )
    assert mp.status_code == 200
    assert mp.json()["position"]["unrealized_pnl"] > 0

    # SELL 10 @ limit 1020
    sell_resp = p10_client.post(
        "/api/v1/paper-trading/orders",
        json={
            "account_id": acct_id,
            "symbol": "INFY",
            "side": "SELL",
            "order_type": "LIMIT",
            "quantity": 10,
            "limit_price": 1020.0,
        },
    )
    sell_id = sell_resp.json()["order"]["order_id"]
    sf = p10_client.post(
        f"/api/v1/paper-trading/orders/{sell_id}/fill",
        json={"fill_quantity": 10, "fill_price": 1030.0},
    )
    assert sf.status_code == 200
    assert sf.json()["fill"]["realized_pnl"] > 0

    # Ledger and snapshots recorded
    ledger = p10_client.get(f"/api/v1/paper-trading/accounts/{acct_id}/ledger").json()["entries"]
    assert len(ledger) == 4  # initial + 2 buys + 1 sell
    snaps = p10_client.get(f"/api/v1/paper-trading/accounts/{acct_id}/snapshots").json()["snapshots"]
    assert len(snaps) >= 4


def test_paper_trading_risk_vetoes_kill_switch_and_cancel(p10_client: TestClient) -> None:
    acct_id = p10_client.post(
        "/api/v1/paper-trading/accounts",
        json={
            "name": "Risk Test",
            "track": "intraday",
            "starting_capital": 500_000.0,
            "max_order_notional": 100_000.0,
            "max_position_weight": 0.20,
        },
    ).json()["account"]["account_id"]

    # Oversized order rejected server-side
    oversized = p10_client.post(
        "/api/v1/paper-trading/orders",
        json={
            "account_id": acct_id,
            "symbol": "TCS",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 50,
            "limit_price": 3500.0,
        },
    ).json()["order"]
    assert oversized["status"] == "REJECTED"
    assert "RISK_VETO" in oversized["rejection_reason"]

    # Excess SELL rejected (long-only)
    short_attempt = p10_client.post(
        "/api/v1/paper-trading/orders",
        json={
            "account_id": acct_id,
            "symbol": "TCS",
            "side": "SELL",
            "order_type": "LIMIT",
            "quantity": 5,
            "limit_price": 3500.0,
        },
    ).json()["order"]
    assert short_attempt["status"] == "REJECTED"

    # Valid BUY order then cancelled -> cannot fill
    ok_buy = p10_client.post(
        "/api/v1/paper-trading/orders",
        json={
            "account_id": acct_id,
            "symbol": "HDFCBANK",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 10,
            "limit_price": 1500.0,
        },
    ).json()["order"]
    cancelled = p10_client.post(f"/api/v1/paper-trading/orders/{ok_buy['order_id']}/cancel").json()["order"]
    assert cancelled["status"] == "CANCELLED"
    after_cancel_fill = p10_client.post(
        f"/api/v1/paper-trading/orders/{ok_buy['order_id']}/fill",
        json={"fill_quantity": 10, "fill_price": 1500.0},
    )
    assert after_cancel_fill.status_code == 400

    # Halt kill switch blocks new BUY entries
    ks = p10_client.post(
        f"/api/v1/paper-trading/accounts/{acct_id}/kill-switch",
        json={"target_state": "HALTED", "reason": "Test emergency halt"},
    )
    assert ks.status_code == 200
    blocked = p10_client.post(
        "/api/v1/paper-trading/orders",
        json={
            "account_id": acct_id,
            "symbol": "HDFCBANK",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 5,
            "limit_price": 1500.0,
        },
    ).json()["order"]
    assert blocked["status"] == "REJECTED"
    assert "kill switch" in blocked["rejection_reason"].lower()


def test_governance_lifecycle_and_workspace_endpoints(p10_client: TestClient) -> None:
    reg = p10_client.post(
        "/api/v1/governance/models",
        json={
            "model_id": "mdl_p10_01",
            "track": "positional",
            "model_name": "ElasticNet Baseline",
            "dataset_version": "ds_v1",
            "feature_version": "f50_v1",
            "target_definition": "t+1 to t+21 excess return",
            "training_period": "2018-2022",
            "validation_period": "2023",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["model"]["state"] == "RESEARCH"

    # Cannot jump directly from RESEARCH -> APPROVED_FOR_PAPER_TRADING
    illegal = p10_client.post(
        "/api/v1/governance/models/mdl_p10_01/transition",
        json={
            "target_state": "APPROVED_FOR_PAPER_TRADING",
            "approver": "Lead Researcher",
            "rationale": "Attempting illegal skip",
        },
    )
    assert illegal.status_code == 400

    # Valid step RESEARCH -> DEVELOPMENT
    valid = p10_client.post(
        "/api/v1/governance/models/mdl_p10_01/transition",
        json={
            "target_state": "DEVELOPMENT",
            "approver": "Lead Researcher",
            "rationale": "Moving model from research into development review.",
        },
    )
    assert valid.status_code == 200
    assert valid.json()["model"]["state"] == "DEVELOPMENT"

    # Workspace metadata routes
    assert p10_client.get("/api/v1/data-center/catalog").json()["status"] == "DATA UNAVAILABLE / NOT CONNECTED"
    assert p10_client.post(
        "/api/v1/experiments",
        json={"name": "Exp 1", "track": "positional", "model_name": "ElasticNet"},
    ).status_code == 201
    assert p10_client.post(
        "/api/v1/backtests",
        json={"strategy_id": "STRAT_CS_MOM", "track": "positional"},
    ).status_code == 201
    assert p10_client.post(
        "/api/v1/settings/preferences",
        json={"key": "default_track", "value": "positional"},
    ).status_code == 200
    assert len(p10_client.get("/api/v1/audit-events").json()["events"]) >= 4


def test_api_key_auth_protects_mutating_endpoints_when_configured(tmp_path: Path) -> None:
    db_file = tmp_path / "auth_test.sqlite"
    settings = Settings(
        app_env="test",
        debug=False,
        database_url=f"sqlite:///{db_file.as_posix()}",
        api_auth_key="secret-test-key",
    )
    app = create_app(settings=settings)
    with TestClient(app) as client:
        # Health stays public
        assert client.get("/api/v1/health").status_code == 200
        # Missing key rejected
        assert client.post(
            "/api/v1/paper-trading/accounts",
            json={"name": "Unauth", "track": "positional", "starting_capital": 100000},
        ).status_code == 401
        # Valid key succeeds
        assert client.post(
            "/api/v1/paper-trading/accounts",
            headers={"X-API-Key": "secret-test-key"},
            json={"name": "AuthOK", "track": "positional", "starting_capital": 100000},
        ).status_code == 201
