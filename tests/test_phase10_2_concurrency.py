"""Phase 10.2 concurrency tests: simultaneous BUY/SELL orders cannot overspend or oversell."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.shared.paper_trading import PaperTradingService


def test_concurrent_buy_orders_cannot_overspend_cash(tmp_path: Path) -> None:
    svc = PaperTradingService(f"sqlite:///{(tmp_path / 'conc.sqlite').as_posix()}")
    acct = svc.create_account(
        name="ConcBuy",
        track="positional",
        starting_capital=100_000.0,
        max_order_notional=100_000.0,
        max_position_weight=1.0,
        max_gross_exposure=1.0,
    )

    def _submit_buy(i: int):
        return svc.submit_order(
            account_id=acct.account_id,
            symbol=f"SYM{i}",
            side="BUY",
            order_type="LIMIT",
            quantity=10,
            limit_price=6_000.0,  # 60,000 each -> at most 1 fits in 100,000
        )

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(_submit_buy, range(4)))

    open_count = sum(1 for r in results if r.status == "OPEN")
    rejected_count = sum(1 for r in results if r.status == "REJECTED")
    assert open_count == 1
    assert rejected_count == 3


def test_concurrent_sell_orders_cannot_oversell_position(tmp_path: Path) -> None:
    svc = PaperTradingService(f"sqlite:///{(tmp_path / 'conc_sell.sqlite').as_posix()}")
    acct = svc.create_account(
        name="ConcSell",
        track="positional",
        starting_capital=500_000.0,
        max_order_notional=200_000.0,
        max_position_weight=0.50,
    )
    buy = svc.submit_order(
        account_id=acct.account_id,
        symbol="INFY",
        side="BUY",
        order_type="LIMIT",
        quantity=10,
        limit_price=1_000.0,
    )
    svc.simulate_fill(order_id=buy.order_id, fill_quantity=10, fill_price=1_000.0)

    def _submit_sell(_i: int):
        return svc.submit_order(
            account_id=acct.account_id,
            symbol="INFY",
            side="SELL",
            order_type="LIMIT",
            quantity=7,  # only 1 of 4 sells can fit in 10 held shares
            limit_price=1_050.0,
        )

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(_submit_sell, range(4)))

    assert sum(1 for r in results if r.status == "OPEN") == 1
    assert sum(1 for r in results if r.status == "REJECTED") == 3
