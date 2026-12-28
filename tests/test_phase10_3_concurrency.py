"""Phase 10.3 multi-session concurrency & rollback verification."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from app.shared.paper_trading import IdempotencyConflictError, PaperTradingService


def test_simultaneous_competing_orders_and_idempotency_conflict(tmp_path: Path) -> None:
    svc = PaperTradingService(f"sqlite:///{(tmp_path / 'p10_3_conc.sqlite').as_posix()}")
    acct = svc.create_account(
        name="MultiSession",
        track="positional",
        starting_capital=100_000.0,
        max_order_notional=100_000.0,
        max_position_weight=1.0,
        max_gross_exposure=1.0,
    )

    def _buy(i: int):
        return svc.submit_order(
            account_id=acct.account_id,
            symbol=f"STK{i}",
            side="BUY",
            order_type="LIMIT",
            quantity=10,
            limit_price=6_500.0,
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(_buy, range(2)))
    assert sum(1 for r in results if r.status == "OPEN") == 1
    assert sum(1 for r in results if r.status == "REJECTED") == 1

    # Same idempotency key with identical payload returns original order
    first = svc.submit_order(
        account_id=acct.account_id,
        symbol="TCS",
        side="BUY",
        order_type="LIMIT",
        quantity=1,
        limit_price=1_000.0,
        client_order_id="cid-unique-1",
    )
    second = svc.submit_order(
        account_id=acct.account_id,
        symbol="TCS",
        side="BUY",
        order_type="LIMIT",
        quantity=1,
        limit_price=1_000.0,
        client_order_id="cid-unique-1",
    )
    assert first.order_id == second.order_id

    with pytest.raises(IdempotencyConflictError):
        svc.submit_order(
            account_id=acct.account_id,
            symbol="TCS",
            side="BUY",
            order_type="LIMIT",
            quantity=2,
            limit_price=1_000.0,
            client_order_id="cid-unique-1",
        )


def test_cancel_while_fill_terminal_guard(tmp_path: Path) -> None:
    svc = PaperTradingService(f"sqlite:///{(tmp_path / 'p10_3_cancel.sqlite').as_posix()}")
    acct = svc.create_account(name="CancelRace", track="intraday", starting_capital=200_000.0)
    order = svc.submit_order(
        account_id=acct.account_id,
        symbol="INFY",
        side="BUY",
        order_type="LIMIT",
        quantity=5,
        limit_price=1_500.0,
    )
    svc.cancel_order(order.order_id)
    with pytest.raises(ValueError, match="terminal status"):
        svc.simulate_fill(order_id=order.order_id, fill_quantity=5, fill_price=1_500.0)
