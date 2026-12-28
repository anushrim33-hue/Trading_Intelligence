"""Paper trading simulation engine and SQLAlchemy repository (research only).

This module simulates virtual orders, partial fills, configurable transaction costs,
positions, cash ledger entries, kill-switch controls, and portfolio snapshots.
It NEVER connects to a live broker, NEVER executes real-money trades, and NEVER
fabricates market prices.

Note: Statutory cost rates below are configurable placeholder research assumptions
and require external verification against current Indian exchange/SEBI circulars.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy import Engine, create_engine, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.shared.db.models import Base
from app.shared.db.paper_models import (
    AuditEventORM,
    CashLedgerORM,
    PaperAccountORM,
    PaperFillORM,
    PaperOrderORM,
    PaperPositionORM,
    PortfolioSnapshotORM,
)

SYMBOL_RE = re.compile(r"^[A-Z0-9._&-]{1,24}$")


@dataclass(frozen=True)
class SimulatedCostSchedule:
    """Configurable research cost schedule (rates are decimal fractions)."""

    brokerage_rate: float = 0.0003  # 3 bps placeholder
    stt_sell_rate: float = 0.0010  # 10 bps placeholder (sell side)
    exchange_rate: float = 0.0000325  # 0.325 bps placeholder
    gst_rate: float = 0.18  # 18% on brokerage + exchange + SEBI
    sebi_rate: float = 0.000001  # 0.01 bps placeholder
    stamp_duty_buy_rate: float = 0.00015  # 1.5 bps placeholder (buy side)
    slippage_bps: float = 2.0  # 2 bps simulated slippage
    schedule_version: str = "research-placeholder-v1"


class IdempotencyConflictError(ValueError):
    """Raised when a reused client_order_id carries a conflicting order payload."""


class PaperAccountView(BaseModel):
    account_id: str
    owner_id: str | None = None
    name: str
    track: Literal["positional", "intraday"]
    currency: str
    starting_capital: float
    cash_balance: float
    realized_pnl: float
    total_costs: float
    max_position_weight: float
    max_order_notional: float
    max_gross_exposure: float
    kill_switch_state: str
    created_at: datetime
    updated_at: datetime


class PaperOrderView(BaseModel):
    order_id: str
    account_id: str
    client_order_id: str | None = None
    track: str
    symbol: str
    side: str
    order_type: str
    quantity: int
    filled_quantity: int
    remaining_quantity: int
    limit_price: float | None
    avg_fill_price: float | None
    status: str
    rejection_reason: str | None
    strategy_id: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class PaperFillView(BaseModel):
    fill_id: str
    order_id: str
    account_id: str
    symbol: str
    side: str
    quantity: int
    fill_price: float
    gross_value: float
    brokerage: float
    stt: float
    exchange_charges: float
    gst: float
    sebi_charges: float
    stamp_duty: float
    slippage: float
    total_cost: float
    realized_pnl: float
    executed_at: datetime


class PaperPositionView(BaseModel):
    account_id: str
    symbol: str
    quantity: int
    avg_entry_price: float
    last_mark_price: float | None
    market_value: float | None
    unrealized_pnl: float | None
    realized_pnl: float
    updated_at: datetime


class CashLedgerView(BaseModel):
    entry_id: str
    account_id: str
    event_type: str
    amount: float
    balance_after: float
    reference_id: str | None
    description: str
    created_at: datetime


class PortfolioSummaryView(BaseModel):
    account_id: str
    track: str
    starting_capital: float
    cash_balance: float
    invested_cost_basis: float
    market_value: float
    equity: float
    realized_pnl: float
    unrealized_pnl: float
    total_costs: float
    drawdown_pct: float
    gross_exposure_pct: float
    open_positions_count: int
    pricing_status: Literal["MARKED", "NO_OPEN_POSITIONS", "UNPRICED_POSITIONS"]
    kill_switch_state: str
    positions: list[PaperPositionView] = Field(default_factory=list)


class SnapshotView(BaseModel):
    snapshot_id: str
    account_id: str
    cash_balance: float
    market_value: float
    equity: float
    realized_pnl: float
    unrealized_pnl: float
    drawdown_pct: float
    recorded_at: datetime


class CostBreakdown(BaseModel):
    brokerage: float
    stt: float
    exchange_charges: float
    gst: float
    sebi_charges: float
    stamp_duty: float
    slippage: float
    total_cost: float


def compute_simulated_costs(
    side: str,
    gross_value: float,
    schedule: SimulatedCostSchedule | None = None,
) -> CostBreakdown:
    """Compute itemized simulated transaction costs for a single fill."""
    cfg = schedule or SimulatedCostSchedule()
    if gross_value < 0:
        raise ValueError("gross_value must be non-negative")
    brokerage = round(gross_value * cfg.brokerage_rate, 4)
    exchange_charges = round(gross_value * cfg.exchange_rate, 4)
    sebi_charges = round(gross_value * cfg.sebi_rate, 4)
    gst = round((brokerage + exchange_charges + sebi_charges) * cfg.gst_rate, 4)
    stt = round(gross_value * cfg.stt_sell_rate, 4) if side == "SELL" else 0.0
    stamp_duty = round(gross_value * cfg.stamp_duty_buy_rate, 4) if side == "BUY" else 0.0
    slippage = round(gross_value * (cfg.slippage_bps / 10000.0), 4)
    total_cost = round(
        brokerage + stt + exchange_charges + gst + sebi_charges + stamp_duty + slippage,
        4,
    )
    return CostBreakdown(
        brokerage=brokerage,
        stt=stt,
        exchange_charges=exchange_charges,
        gst=gst,
        sebi_charges=sebi_charges,
        stamp_duty=stamp_duty,
        slippage=slippage,
        total_cost=total_cost,
    )


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _clean_symbol(raw: str) -> str:
    sym = raw.strip().upper()
    if not SYMBOL_RE.match(sym):
        raise ValueError(f"Invalid symbol format: '{raw}'")
    return sym


def _record_audit(
    session: Session,
    *,
    category: str,
    action: str,
    actor: str,
    entity_type: str,
    entity_id: str,
    details: dict,
) -> None:
    session.add(
        AuditEventORM(
            event_id=f"aud_{uuid.uuid4().hex[:12]}",
            category=category,
            action=action,
            actor=actor,
            entity_type=entity_type,
            entity_id=entity_id,
            details_json=json.dumps(details, default=str),
            created_at=_now(),
        )
    )


def _to_account_view(row: PaperAccountORM) -> PaperAccountView:
    return PaperAccountView(
        account_id=row.account_id,
        owner_id=row.owner_id,
        name=row.name,
        track=row.track,  # type: ignore[arg-type]
        currency=row.currency,
        starting_capital=round(row.starting_capital, 4),
        cash_balance=round(row.cash_balance, 4),
        realized_pnl=round(row.realized_pnl, 4),
        total_costs=round(row.total_costs, 4),
        max_position_weight=row.max_position_weight,
        max_order_notional=row.max_order_notional,
        max_gross_exposure=row.max_gross_exposure,
        kill_switch_state=row.kill_switch_state,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_order_view(row: PaperOrderORM) -> PaperOrderView:
    return PaperOrderView(
        order_id=row.order_id,
        account_id=row.account_id,
        client_order_id=row.client_order_id,
        track=row.track,
        symbol=row.symbol,
        side=row.side,
        order_type=row.order_type,
        quantity=row.quantity,
        filled_quantity=row.filled_quantity,
        remaining_quantity=row.remaining_quantity,
        limit_price=row.limit_price,
        avg_fill_price=row.avg_fill_price,
        status=row.status,
        rejection_reason=row.rejection_reason,
        strategy_id=row.strategy_id,
        notes=row.notes,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_fill_view(row: PaperFillORM) -> PaperFillView:
    return PaperFillView(
        fill_id=row.fill_id,
        order_id=row.order_id,
        account_id=row.account_id,
        symbol=row.symbol,
        side=row.side,
        quantity=row.quantity,
        fill_price=row.fill_price,
        gross_value=row.gross_value,
        brokerage=row.brokerage,
        stt=row.stt,
        exchange_charges=row.exchange_charges,
        gst=row.gst,
        sebi_charges=row.sebi_charges,
        stamp_duty=row.stamp_duty,
        slippage=row.slippage,
        total_cost=row.total_cost,
        realized_pnl=row.realized_pnl,
        executed_at=row.executed_at,
    )


class PaperTradingService:
    """Stateful paper trading engine backed by SQLAlchemy (PostgreSQL / SQLite)."""

    def __init__(
        self,
        database_url: str,
        cost_schedule: SimulatedCostSchedule | None = None,
    ) -> None:
        connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
        self.engine: Engine = create_engine(database_url, future=True, connect_args=connect_args)
        if self.engine.dialect.name == "sqlite":
            @event.listens_for(self.engine, "connect")
            def _set_fk(dbapi_conn, _conn_record) -> None:
                cur = dbapi_conn.cursor()
                cur.execute("PRAGMA foreign_keys=ON")
                cur.close()
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)
        self._write_lock = threading.RLock()
        self.cost_schedule = cost_schedule or SimulatedCostSchedule()
        Base.metadata.create_all(self.engine)

    def create_account(
        self,
        *,
        name: str,
        track: Literal["positional", "intraday"] = "positional",
        starting_capital: float = 1_000_000.0,
        max_position_weight: float = 0.20,
        max_order_notional: float = 250_000.0,
        max_gross_exposure: float = 1.0,
        owner_id: str | None = None,
        actor: str = "researcher",
    ) -> PaperAccountView:
        if starting_capital <= 0:
            raise ValueError("starting_capital must be positive")
        if not (0 < max_position_weight <= 1.0):
            raise ValueError("max_position_weight must be in (0, 1]")
        if max_order_notional <= 0:
            raise ValueError("max_order_notional must be positive")
        if not (0 < max_gross_exposure <= 1.0):
            raise ValueError("max_gross_exposure must be in (0, 1]")
        if track not in ("positional", "intraday"):
            raise ValueError("track must be 'positional' or 'intraday'")

        now = _now()
        account_id = f"pa_{uuid.uuid4().hex[:10]}"
        with self._session_factory() as session:
            acct = PaperAccountORM(
                account_id=account_id,
                owner_id=owner_id,
                name=name.strip(),
                track=track,
                currency="INR",
                starting_capital=float(starting_capital),
                cash_balance=float(starting_capital),
                realized_pnl=0.0,
                total_costs=0.0,
                max_position_weight=float(max_position_weight),
                max_order_notional=float(max_order_notional),
                max_gross_exposure=float(max_gross_exposure),
                kill_switch_state="ACTIVE",
                created_at=now,
                updated_at=now,
            )
            session.add(acct)
            session.flush()
            session.add(
                CashLedgerORM(
                    entry_id=f"led_{uuid.uuid4().hex[:12]}",
                    account_id=account_id,
                    event_type="INITIAL_DEPOSIT",
                    amount=float(starting_capital),
                    balance_after=float(starting_capital),
                    reference_id=account_id,
                    description="Initial virtual paper trading capital (not real money).",
                    created_at=now,
                )
            )
            session.add(
                PortfolioSnapshotORM(
                    snapshot_id=f"snap_{uuid.uuid4().hex[:12]}",
                    account_id=account_id,
                    cash_balance=float(starting_capital),
                    market_value=0.0,
                    equity=float(starting_capital),
                    realized_pnl=0.0,
                    unrealized_pnl=0.0,
                    drawdown_pct=0.0,
                    recorded_at=now,
                )
            )
            _record_audit(
                session,
                category="paper_trading",
                action="ACCOUNT_CREATED",
                actor=actor,
                entity_type="paper_account",
                entity_id=account_id,
                details={
                    "name": name.strip(),
                    "track": track,
                    "starting_capital": starting_capital,
                },
            )
            session.commit()
            return _to_account_view(acct)

    def list_accounts(
        self, track: str | None = None, owner_id: str | None = None
    ) -> list[PaperAccountView]:
        with self._session_factory() as session:
            stmt = select(PaperAccountORM).order_by(PaperAccountORM.created_at.desc())
            if track:
                stmt = stmt.where(PaperAccountORM.track == track)
            if owner_id is not None:
                stmt = stmt.where(PaperAccountORM.owner_id == owner_id)
            rows = session.scalars(stmt).all()
            return [_to_account_view(r) for r in rows]

    def get_account(self, account_id: str) -> PaperAccountView | None:
        with self._session_factory() as session:
            row = session.get(PaperAccountORM, account_id)
            return _to_account_view(row) if row else None

    def set_kill_switch(
        self,
        account_id: str,
        target_state: Literal["ACTIVE", "HALTED"],
        *,
        reason: str,
        actor: str = "researcher",
    ) -> PaperAccountView:
        if target_state not in ("ACTIVE", "HALTED"):
            raise ValueError("target_state must be 'ACTIVE' or 'HALTED'")
        with self._session_factory() as session:
            acct = session.get(PaperAccountORM, account_id)
            if acct is None:
                raise KeyError(f"Paper account '{account_id}' not found")
            prev = acct.kill_switch_state
            acct.kill_switch_state = target_state
            acct.updated_at = _now()
            _record_audit(
                session,
                category="risk_control",
                action="KILL_SWITCH_CHANGED",
                actor=actor,
                entity_type="paper_account",
                entity_id=account_id,
                details={"from_state": prev, "to_state": target_state, "reason": reason},
            )
            session.commit()
            return _to_account_view(acct)

    def submit_order(
        self,
        *,
        account_id: str,
        symbol: str,
        side: Literal["BUY", "SELL"],
        order_type: Literal["MARKET", "LIMIT"],
        quantity: int,
        limit_price: float | None = None,
        reference_price: float | None = None,
        client_order_id: str | None = None,
        strategy_id: str | None = None,
        notes: str | None = None,
        actor: str = "researcher",
    ) -> PaperOrderView:
        clean_sym = _clean_symbol(symbol)
        if side not in ("BUY", "SELL"):
            raise ValueError("side must be 'BUY' or 'SELL'")
        if order_type not in ("MARKET", "LIMIT"):
            raise ValueError("order_type must be 'MARKET' or 'LIMIT'")
        if quantity <= 0:
            raise ValueError("quantity must be a positive integer")
        if order_type == "LIMIT" and (limit_price is None or limit_price <= 0):
            raise ValueError("LIMIT orders require a positive limit_price")
        if reference_price is not None and reference_price <= 0:
            raise ValueError("reference_price must be positive when supplied")

        clean_cid = client_order_id.strip() if client_order_id and client_order_id.strip() else None
        payload_hash = hashlib.sha256(
            json.dumps(
                {
                    "account_id": account_id,
                    "symbol": clean_sym,
                    "side": side,
                    "order_type": order_type,
                    "quantity": quantity,
                    "limit_price": limit_price,
                    "reference_price": reference_price,
                    "strategy_id": strategy_id,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()

        now = _now()
        order_id = f"po_{uuid.uuid4().hex[:10]}"

        with self._write_lock, self._session_factory() as session:
            acct_stmt = select(PaperAccountORM).where(PaperAccountORM.account_id == account_id)
            if self.engine.dialect.name == "postgresql":
                acct_stmt = acct_stmt.with_for_update()
            acct = session.scalar(acct_stmt)
            if acct is None:
                raise KeyError(f"Paper account '{account_id}' not found")

            # Order idempotency check
            if clean_cid is not None:
                existing = session.scalar(
                    select(PaperOrderORM).where(
                        PaperOrderORM.account_id == account_id,
                        PaperOrderORM.client_order_id == clean_cid,
                    )
                )
                if existing is not None:
                    if existing.payload_hash == payload_hash:
                        return _to_order_view(existing)
                    raise IdempotencyConflictError(
                        f"client_order_id '{clean_cid}' was already used with a different order payload."
                    )

            rejection_reason: str | None = None
            pos_stmt = select(PaperPositionORM).where(
                PaperPositionORM.account_id == account_id,
                PaperPositionORM.symbol == clean_sym,
            )
            if self.engine.dialect.name == "postgresql":
                pos_stmt = pos_stmt.with_for_update()
            pos = session.scalar(pos_stmt)
            held_qty = pos.quantity if pos else 0
            est_price = limit_price if order_type == "LIMIT" else reference_price

            # Reserve cash / shares committed by existing OPEN or PARTIALLY_FILLED orders
            open_orders = session.scalars(
                select(PaperOrderORM).where(
                    PaperOrderORM.account_id == account_id,
                    PaperOrderORM.status.in_(("OPEN", "PARTIALLY_FILLED")),
                )
            ).all()
            reserved_cash = 0.0
            reserved_buy_notional = 0.0
            reserved_sell_qty = 0
            for oo in open_orders:
                if oo.side == "BUY" and oo.limit_price is not None:
                    oo_notional = oo.remaining_quantity * oo.limit_price
                    oo_cost = compute_simulated_costs("BUY", oo_notional, self.cost_schedule).total_cost
                    reserved_buy_notional += oo_notional
                    reserved_cash += oo_notional + oo_cost
                elif oo.side == "SELL" and oo.symbol == clean_sym:
                    reserved_sell_qty += oo.remaining_quantity

            available_cash = max(0.0, acct.cash_balance - reserved_cash)
            available_sell_qty = max(0, held_qty - reserved_sell_qty)

            # Server-side risk gates (cannot be bypassed by caller)
            if side == "BUY" and acct.kill_switch_state == "HALTED":
                rejection_reason = "RISK_VETO: Account kill switch is HALTED; new BUY entries blocked."
            elif side == "SELL" and quantity > available_sell_qty:
                rejection_reason = (
                    f"RISK_VETO: Long-only paper engine cannot sell {quantity} shares "
                    f"of {clean_sym} (held={held_qty}, reserved_open_sells={reserved_sell_qty}, "
                    f"available={available_sell_qty})."
                )
            elif side == "BUY" and est_price is None:
                rejection_reason = (
                    "RISK_VETO: MARKET BUY orders require a positive reference_price "
                    "so server-side notional, cash, and exposure risk checks cannot be bypassed."
                )
            elif side == "BUY" and est_price is not None:
                est_notional = est_price * quantity
                if est_notional > acct.max_order_notional:
                    rejection_reason = (
                        f"RISK_VETO: Estimated notional {est_notional:.2f} exceeds "
                        f"max_order_notional {acct.max_order_notional:.2f}."
                    )
                else:
                    est_cost = compute_simulated_costs(side, est_notional, self.cost_schedule).total_cost
                    if est_notional + est_cost > available_cash:
                        rejection_reason = (
                            f"RISK_VETO: Insufficient available cash ({available_cash:.2f}; "
                            f"balance={acct.cash_balance:.2f}, reserved={reserved_cash:.2f}) "
                            f"for order + est costs ({est_notional + est_cost:.2f})."
                        )
                    else:
                        existing_sym_value = held_qty * (
                            (pos.last_mark_price or pos.avg_entry_price) if pos else 0.0
                        )
                        new_sym_value = existing_sym_value + est_notional
                        equity_est = self._compute_equity_in_session(session, acct)
                        current_mv = max(0.0, equity_est - acct.cash_balance)
                        projected_gross = current_mv + reserved_buy_notional + est_notional
                        if equity_est > 0 and (new_sym_value / equity_est) > acct.max_position_weight:
                            rejection_reason = (
                                f"RISK_VETO: Projected position weight "
                                f"{(new_sym_value / equity_est):.2%} exceeds "
                                f"max_position_weight {acct.max_position_weight:.2%}."
                            )
                        elif equity_est > 0 and (projected_gross / equity_est) > acct.max_gross_exposure:
                            rejection_reason = (
                                f"RISK_VETO: Projected gross exposure "
                                f"{(projected_gross / equity_est):.2%} exceeds "
                                f"max_gross_exposure {acct.max_gross_exposure:.2%}."
                            )

            order = PaperOrderORM(
                order_id=order_id,
                account_id=account_id,
                client_order_id=clean_cid,
                payload_hash=payload_hash,
                track=acct.track,
                symbol=clean_sym,
                side=side,
                order_type=order_type,
                quantity=quantity,
                filled_quantity=0,
                remaining_quantity=0 if rejection_reason else quantity,
                limit_price=limit_price,
                avg_fill_price=None,
                status="REJECTED" if rejection_reason else "OPEN",
                rejection_reason=rejection_reason,
                strategy_id=strategy_id,
                notes=notes,
                created_at=now,
                updated_at=now,
            )
            session.add(order)
            _record_audit(
                session,
                category="paper_trading",
                action="ORDER_REJECTED" if rejection_reason else "ORDER_SUBMITTED",
                actor=actor,
                entity_type="paper_order",
                entity_id=order_id,
                details={
                    "account_id": account_id,
                    "symbol": clean_sym,
                    "side": side,
                    "order_type": order_type,
                    "quantity": quantity,
                    "limit_price": limit_price,
                    "rejection_reason": rejection_reason,
                },
            )
            try:
                session.commit()
            except IntegrityError as exc:
                session.rollback()
                if clean_cid is not None:
                    existing = session.scalar(
                        select(PaperOrderORM).where(
                            PaperOrderORM.account_id == account_id,
                            PaperOrderORM.client_order_id == clean_cid,
                        )
                    )
                    if existing is not None and existing.payload_hash == payload_hash:
                        return _to_order_view(existing)
                    raise IdempotencyConflictError(
                        f"client_order_id '{clean_cid}' conflict on concurrent submission."
                    ) from exc
                raise
            return _to_order_view(order)

    def simulate_fill(
        self,
        *,
        order_id: str,
        fill_quantity: int,
        fill_price: float,
        actor: str = "simulator",
    ) -> PaperFillView:
        """Apply a simulated full or partial fill to an open paper order."""
        if fill_quantity <= 0:
            raise ValueError("fill_quantity must be positive")
        if fill_price <= 0:
            raise ValueError("fill_price must be positive")

        now = _now()
        with self._write_lock, self._session_factory() as session:
            order = session.get(PaperOrderORM, order_id)
            if order is None:
                raise KeyError(f"Order '{order_id}' not found")
            if order.status in ("FILLED", "CANCELLED", "REJECTED"):
                raise ValueError(f"Cannot fill order in terminal status '{order.status}'")
            if fill_quantity > order.remaining_quantity:
                raise ValueError(
                    f"fill_quantity ({fill_quantity}) exceeds remaining_quantity ({order.remaining_quantity})"
                )
            if order.order_type == "LIMIT" and order.limit_price is not None:
                if order.side == "BUY" and fill_price > order.limit_price:
                    raise ValueError(
                        f"BUY limit order cannot fill at {fill_price} above limit {order.limit_price}"
                    )
                if order.side == "SELL" and fill_price < order.limit_price:
                    raise ValueError(
                        f"SELL limit order cannot fill at {fill_price} below limit {order.limit_price}"
                    )

            acct = session.get(PaperAccountORM, order.account_id)
            assert acct is not None
            gross_value = round(fill_quantity * fill_price, 4)
            costs = compute_simulated_costs(order.side, gross_value, self.cost_schedule)

            pos = session.scalar(
                select(PaperPositionORM).where(
                    PaperPositionORM.account_id == acct.account_id,
                    PaperPositionORM.symbol == order.symbol,
                )
            )

            realized_pnl = 0.0
            if order.side == "BUY":
                cash_delta = -(gross_value + costs.total_cost)
                if acct.cash_balance + cash_delta < -1e-6:
                    raise ValueError(
                        f"Insufficient cash balance ({acct.cash_balance:.2f}) for fill + costs ({-cash_delta:.2f})"
                    )
                if pos is None:
                    pos = PaperPositionORM(
                        account_id=acct.account_id,
                        symbol=order.symbol,
                        quantity=fill_quantity,
                        avg_entry_price=fill_price,
                        last_mark_price=fill_price,
                        realized_pnl=0.0,
                        updated_at=now,
                    )
                    session.add(pos)
                else:
                    total_qty = pos.quantity + fill_quantity
                    pos.avg_entry_price = round(
                        ((pos.quantity * pos.avg_entry_price) + gross_value) / total_qty,
                        6,
                    )
                    pos.quantity = total_qty
                    pos.last_mark_price = fill_price
                    pos.updated_at = now
            else:
                if pos is None or pos.quantity < fill_quantity:
                    held = pos.quantity if pos else 0
                    raise ValueError(
                        f"Cannot fill SELL {fill_quantity} shares of {order.symbol}; held={held}"
                    )
                realized_pnl = round(
                    (fill_price - pos.avg_entry_price) * fill_quantity - costs.total_cost,
                    4,
                )
                cash_delta = gross_value - costs.total_cost
                pos.quantity -= fill_quantity
                pos.realized_pnl = round(pos.realized_pnl + realized_pnl, 4)
                pos.last_mark_price = fill_price
                pos.updated_at = now
                if pos.quantity == 0:
                    pos.avg_entry_price = 0.0

            acct.cash_balance = round(acct.cash_balance + cash_delta, 4)
            acct.realized_pnl = round(acct.realized_pnl + realized_pnl, 4)
            acct.total_costs = round(acct.total_costs + costs.total_cost, 4)
            acct.updated_at = now

            prev_filled = order.filled_quantity
            prev_notional = (order.avg_fill_price or 0.0) * prev_filled
            new_filled = prev_filled + fill_quantity
            order.filled_quantity = new_filled
            order.remaining_quantity = order.quantity - new_filled
            order.avg_fill_price = round((prev_notional + gross_value) / new_filled, 6)
            order.status = "FILLED" if order.remaining_quantity == 0 else "PARTIALLY_FILLED"
            order.updated_at = now

            fill_id = f"pf_{uuid.uuid4().hex[:10]}"
            fill = PaperFillORM(
                fill_id=fill_id,
                order_id=order.order_id,
                account_id=acct.account_id,
                symbol=order.symbol,
                side=order.side,
                quantity=fill_quantity,
                fill_price=fill_price,
                gross_value=gross_value,
                brokerage=costs.brokerage,
                stt=costs.stt,
                exchange_charges=costs.exchange_charges,
                gst=costs.gst,
                sebi_charges=costs.sebi_charges,
                stamp_duty=costs.stamp_duty,
                slippage=costs.slippage,
                total_cost=costs.total_cost,
                realized_pnl=realized_pnl,
                executed_at=now,
            )
            session.add(fill)
            session.add(
                CashLedgerORM(
                    entry_id=f"led_{uuid.uuid4().hex[:12]}",
                    account_id=acct.account_id,
                    event_type=f"FILL_{order.side}",
                    amount=round(cash_delta, 4),
                    balance_after=acct.cash_balance,
                    reference_id=fill_id,
                    description=(
                        f"Simulated {order.side} {fill_quantity} {order.symbol} @ {fill_price:.2f} "
                        f"(cost={costs.total_cost:.2f})"
                    ),
                    created_at=now,
                )
            )
            self._record_snapshot_in_session(session, acct, now)
            _record_audit(
                session,
                category="paper_trading",
                action="ORDER_FILLED" if order.status == "FILLED" else "ORDER_PARTIALLY_FILLED",
                actor=actor,
                entity_type="paper_fill",
                entity_id=fill_id,
                details={
                    "order_id": order.order_id,
                    "symbol": order.symbol,
                    "side": order.side,
                    "quantity": fill_quantity,
                    "fill_price": fill_price,
                    "total_cost": costs.total_cost,
                    "realized_pnl": realized_pnl,
                },
            )
            session.commit()
            return _to_fill_view(fill)

    def cancel_order(self, order_id: str, *, actor: str = "researcher") -> PaperOrderView:
        with self._session_factory() as session:
            order = session.get(PaperOrderORM, order_id)
            if order is None:
                raise KeyError(f"Order '{order_id}' not found")
            if order.status in ("FILLED", "CANCELLED", "REJECTED"):
                raise ValueError(f"Order '{order_id}' is already in terminal status '{order.status}'")
            order.status = "CANCELLED"
            order.remaining_quantity = 0
            order.updated_at = _now()
            _record_audit(
                session,
                category="paper_trading",
                action="ORDER_CANCELLED",
                actor=actor,
                entity_type="paper_order",
                entity_id=order_id,
                details={"account_id": order.account_id, "symbol": order.symbol},
            )
            session.commit()
            return _to_order_view(order)

    def mark_position_price(
        self,
        *,
        account_id: str,
        symbol: str,
        mark_price: float,
        actor: str = "researcher",
    ) -> PaperPositionView:
        if mark_price <= 0:
            raise ValueError("mark_price must be positive")
        clean_sym = _clean_symbol(symbol)
        now = _now()
        with self._session_factory() as session:
            acct = session.get(PaperAccountORM, account_id)
            if acct is None:
                raise KeyError(f"Paper account '{account_id}' not found")
            pos = session.scalar(
                select(PaperPositionORM).where(
                    PaperPositionORM.account_id == account_id,
                    PaperPositionORM.symbol == clean_sym,
                )
            )
            if pos is None or pos.quantity == 0:
                raise KeyError(f"No open position for '{clean_sym}' in account '{account_id}'")
            pos.last_mark_price = float(mark_price)
            pos.updated_at = now
            self._record_snapshot_in_session(session, acct, now)
            _record_audit(
                session,
                category="paper_trading",
                action="POSITION_MARKED",
                actor=actor,
                entity_type="paper_position",
                entity_id=f"{account_id}:{clean_sym}",
                details={"mark_price": mark_price},
            )
            session.commit()
            mv = round(pos.quantity * mark_price, 4)
            upnl = round((mark_price - pos.avg_entry_price) * pos.quantity, 4)
            return PaperPositionView(
                account_id=pos.account_id,
                symbol=pos.symbol,
                quantity=pos.quantity,
                avg_entry_price=pos.avg_entry_price,
                last_mark_price=pos.last_mark_price,
                market_value=mv,
                unrealized_pnl=upnl,
                realized_pnl=pos.realized_pnl,
                updated_at=pos.updated_at,
            )

    def get_portfolio_summary(self, account_id: str) -> PortfolioSummaryView:
        with self._session_factory() as session:
            acct = session.get(PaperAccountORM, account_id)
            if acct is None:
                raise KeyError(f"Paper account '{account_id}' not found")
            rows = session.scalars(
                select(PaperPositionORM).where(
                    PaperPositionORM.account_id == account_id,
                    PaperPositionORM.quantity > 0,
                )
            ).all()
            positions: list[PaperPositionView] = []
            market_value = 0.0
            invested_cost_basis = 0.0
            unrealized_pnl = 0.0
            unpriced = False
            for r in rows:
                invested_cost_basis += r.quantity * r.avg_entry_price
                if r.last_mark_price is not None:
                    mv = round(r.quantity * r.last_mark_price, 4)
                    upnl = round((r.last_mark_price - r.avg_entry_price) * r.quantity, 4)
                    market_value += mv
                    unrealized_pnl += upnl
                else:
                    mv = None
                    upnl = None
                    unpriced = True
                positions.append(
                    PaperPositionView(
                        account_id=r.account_id,
                        symbol=r.symbol,
                        quantity=r.quantity,
                        avg_entry_price=round(r.avg_entry_price, 4),
                        last_mark_price=r.last_mark_price,
                        market_value=mv,
                        unrealized_pnl=upnl,
                        realized_pnl=round(r.realized_pnl, 4),
                        updated_at=r.updated_at,
                    )
                )
            equity = round(acct.cash_balance + market_value, 4)
            peak_equity = max(
                acct.starting_capital,
                *[
                    s.equity
                    for s in session.scalars(
                        select(PortfolioSnapshotORM).where(
                            PortfolioSnapshotORM.account_id == account_id
                        )
                    ).all()
                ],
                equity,
            )
            drawdown_pct = (
                round(((equity - peak_equity) / peak_equity) * 100.0, 4)
                if peak_equity > 0
                else 0.0
            )
            gross_exposure_pct = (
                round((market_value / equity) * 100.0, 4) if equity > 0 else 0.0
            )
            if not rows:
                pricing_status: Literal["MARKED", "NO_OPEN_POSITIONS", "UNPRICED_POSITIONS"] = "NO_OPEN_POSITIONS"
            elif unpriced:
                pricing_status = "UNPRICED_POSITIONS"
            else:
                pricing_status = "MARKED"
            return PortfolioSummaryView(
                account_id=acct.account_id,
                track=acct.track,
                starting_capital=round(acct.starting_capital, 4),
                cash_balance=round(acct.cash_balance, 4),
                invested_cost_basis=round(invested_cost_basis, 4),
                market_value=round(market_value, 4),
                equity=equity,
                realized_pnl=round(acct.realized_pnl, 4),
                unrealized_pnl=round(unrealized_pnl, 4),
                total_costs=round(acct.total_costs, 4),
                drawdown_pct=drawdown_pct,
                gross_exposure_pct=gross_exposure_pct,
                open_positions_count=len(rows),
                pricing_status=pricing_status,
                kill_switch_state=acct.kill_switch_state,
                positions=positions,
            )

    def list_orders(self, account_id: str | None = None) -> list[PaperOrderView]:
        with self._session_factory() as session:
            stmt = select(PaperOrderORM).order_by(PaperOrderORM.created_at.desc())
            if account_id:
                stmt = stmt.where(PaperOrderORM.account_id == account_id)
            return [_to_order_view(r) for r in session.scalars(stmt).all()]

    def list_fills(self, account_id: str | None = None) -> list[PaperFillView]:
        with self._session_factory() as session:
            stmt = select(PaperFillORM).order_by(PaperFillORM.executed_at.desc())
            if account_id:
                stmt = stmt.where(PaperFillORM.account_id == account_id)
            return [_to_fill_view(r) for r in session.scalars(stmt).all()]

    def list_ledger(self, account_id: str) -> list[CashLedgerView]:
        with self._session_factory() as session:
            rows = session.scalars(
                select(CashLedgerORM)
                .where(CashLedgerORM.account_id == account_id)
                .order_by(CashLedgerORM.created_at.asc())
            ).all()
            return [
                CashLedgerView(
                    entry_id=r.entry_id,
                    account_id=r.account_id,
                    event_type=r.event_type,
                    amount=r.amount,
                    balance_after=r.balance_after,
                    reference_id=r.reference_id,
                    description=r.description,
                    created_at=r.created_at,
                )
                for r in rows
            ]

    def list_snapshots(self, account_id: str) -> list[SnapshotView]:
        with self._session_factory() as session:
            rows = session.scalars(
                select(PortfolioSnapshotORM)
                .where(PortfolioSnapshotORM.account_id == account_id)
                .order_by(PortfolioSnapshotORM.recorded_at.asc())
            ).all()
            return [
                SnapshotView(
                    snapshot_id=r.snapshot_id,
                    account_id=r.account_id,
                    cash_balance=r.cash_balance,
                    market_value=r.market_value,
                    equity=r.equity,
                    realized_pnl=r.realized_pnl,
                    unrealized_pnl=r.unrealized_pnl,
                    drawdown_pct=r.drawdown_pct,
                    recorded_at=r.recorded_at,
                )
                for r in rows
            ]

    def _compute_equity_in_session(self, session: Session, acct: PaperAccountORM) -> float:
        rows = session.scalars(
            select(PaperPositionORM).where(
                PaperPositionORM.account_id == acct.account_id,
                PaperPositionORM.quantity > 0,
            )
        ).all()
        mv = sum(
            r.quantity * (r.last_mark_price if r.last_mark_price is not None else r.avg_entry_price)
            for r in rows
        )
        return acct.cash_balance + mv

    def _record_snapshot_in_session(
        self, session: Session, acct: PaperAccountORM, now: datetime
    ) -> None:
        rows = session.scalars(
            select(PaperPositionORM).where(
                PaperPositionORM.account_id == acct.account_id,
                PaperPositionORM.quantity > 0,
            )
        ).all()
        mv = sum(
            r.quantity * (r.last_mark_price if r.last_mark_price is not None else r.avg_entry_price)
            for r in rows
        )
        upnl = sum(
            ((r.last_mark_price if r.last_mark_price is not None else r.avg_entry_price) - r.avg_entry_price)
            * r.quantity
            for r in rows
        )
        equity = round(acct.cash_balance + mv, 4)
        peak_equity = max(
            acct.starting_capital,
            *[
                s.equity
                for s in session.scalars(
                    select(PortfolioSnapshotORM).where(
                        PortfolioSnapshotORM.account_id == acct.account_id
                    )
                ).all()
            ],
            equity,
        )
        dd = round(((equity - peak_equity) / peak_equity) * 100.0, 4) if peak_equity > 0 else 0.0
        session.add(
            PortfolioSnapshotORM(
                snapshot_id=f"snap_{uuid.uuid4().hex[:12]}",
                account_id=acct.account_id,
                cash_balance=round(acct.cash_balance, 4),
                market_value=round(mv, 4),
                equity=equity,
                realized_pnl=round(acct.realized_pnl, 4),
                unrealized_pnl=round(upnl, 4),
                drawdown_pct=dd,
                recorded_at=now,
            )
        )
