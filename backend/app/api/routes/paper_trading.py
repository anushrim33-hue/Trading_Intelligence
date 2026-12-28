"""Paper trading API routes with RBAC, ownership isolation, and order idempotency."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.api.deps import get_paper_service
from app.core.security import get_optional_user, require_roles, verify_api_key
from app.shared.auth import TokenPayload, UserRole
from app.shared.paper_trading import (
    IdempotencyConflictError,
    PaperAccountView,
    PaperTradingService,
)

router = APIRouter(prefix="/paper-trading", tags=["paper-trading"])

_TRADER_ROLES = (UserRole.ADMIN, UserRole.PAPER_TRADER, UserRole.RESEARCHER)


def _assert_account_access(
    account_id: str,
    service: PaperTradingService,
    user: TokenPayload | None,
) -> PaperAccountView:
    acct = service.get_account(account_id)
    if acct is None:
        raise HTTPException(status_code=404, detail=f"Account '{account_id}' not found")
    if user is not None and user.role != UserRole.ADMIN and acct.owner_id != user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you do not own this paper trading account.",
        )
    return acct


class CreateAccountRequest(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    track: Literal["positional", "intraday"] = "positional"
    starting_capital: float = Field(default=1_000_000.0, gt=0)
    max_position_weight: float = Field(default=0.20, gt=0, le=1.0)
    max_order_notional: float = Field(default=250_000.0, gt=0)
    max_gross_exposure: float = Field(default=1.0, gt=0, le=1.0)


class SubmitOrderRequest(BaseModel):
    account_id: str
    symbol: str = Field(min_length=1, max_length=24)
    side: Literal["BUY", "SELL"]
    order_type: Literal["MARKET", "LIMIT"] = "LIMIT"
    quantity: int = Field(gt=0)
    limit_price: float | None = Field(default=None, gt=0)
    reference_price: float | None = Field(default=None, gt=0)
    client_order_id: str | None = Field(default=None, max_length=128)
    strategy_id: str | None = None
    notes: str | None = None


class SimulateFillRequest(BaseModel):
    fill_quantity: int = Field(gt=0)
    fill_price: float = Field(gt=0)


class MarkPriceRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=24)
    mark_price: float = Field(gt=0)


class KillSwitchRequest(BaseModel):
    target_state: Literal["ACTIVE", "HALTED"]
    reason: str = Field(min_length=1, max_length=512)


@router.get("/accounts", summary="List virtual paper trading accounts (scoped to caller)")
def list_accounts(
    track: str | None = Query(default=None),
    user: TokenPayload | None = Depends(get_optional_user),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    owner_filter = None if (user is None or user.role == UserRole.ADMIN) else user.user_id
    accounts = service.list_accounts(track=track, owner_id=owner_filter)
    return {
        "execution_mode": "PAPER_SIMULATION_ONLY",
        "broker_connected": False,
        "accounts": [a.model_dump(mode="json") for a in accounts],
    }


@router.post(
    "/accounts",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    summary="Create a virtual paper trading account",
)
def create_account(
    payload: CreateAccountRequest,
    user: TokenPayload | None = Depends(require_roles(*_TRADER_ROLES)),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    try:
        account = service.create_account(
            **payload.model_dump(),
            owner_id=user.user_id if user else None,
            actor=user.user_id if user else "researcher",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"account": account.model_dump(mode="json")}


@router.get("/accounts/{account_id}/portfolio", summary="Get paper portfolio summary")
def get_portfolio(
    account_id: str,
    user: TokenPayload | None = Depends(get_optional_user),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    _assert_account_access(account_id, service, user)
    summary = service.get_portfolio_summary(account_id)
    return {"portfolio": summary.model_dump(mode="json")}


@router.get("/accounts/{account_id}/ledger", summary="Get immutable cash ledger")
def get_ledger(
    account_id: str,
    user: TokenPayload | None = Depends(get_optional_user),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    _assert_account_access(account_id, service, user)
    return {"entries": [e.model_dump(mode="json") for e in service.list_ledger(account_id)]}


@router.get("/accounts/{account_id}/snapshots", summary="Get portfolio equity snapshots")
def get_snapshots(
    account_id: str,
    user: TokenPayload | None = Depends(get_optional_user),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    _assert_account_access(account_id, service, user)
    return {"snapshots": [s.model_dump(mode="json") for s in service.list_snapshots(account_id)]}


@router.post(
    "/accounts/{account_id}/kill-switch",
    dependencies=[Depends(verify_api_key)],
    summary="Update account kill-switch state",
)
def update_kill_switch(
    account_id: str,
    payload: KillSwitchRequest,
    user: TokenPayload | None = Depends(require_roles(*_TRADER_ROLES)),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    _assert_account_access(account_id, service, user)
    try:
        acct = service.set_kill_switch(
            account_id,
            payload.target_state,
            reason=payload.reason,
            actor=user.user_id if user else "researcher",
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"account": acct.model_dump(mode="json")}


@router.post(
    "/accounts/{account_id}/mark-price",
    dependencies=[Depends(verify_api_key)],
    summary="Record explicit mark price for an open simulated position",
)
def mark_position(
    account_id: str,
    payload: MarkPriceRequest,
    user: TokenPayload | None = Depends(require_roles(*_TRADER_ROLES)),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    _assert_account_access(account_id, service, user)
    try:
        pos = service.mark_position_price(
            account_id=account_id,
            symbol=payload.symbol,
            mark_price=payload.mark_price,
            actor=user.user_id if user else "researcher",
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"position": pos.model_dump(mode="json")}


@router.get("/orders", summary="List simulated orders (scoped to caller)")
def list_orders(
    account_id: str | None = Query(default=None),
    user: TokenPayload | None = Depends(get_optional_user),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    if account_id:
        _assert_account_access(account_id, service, user)
        return {"orders": [o.model_dump(mode="json") for o in service.list_orders(account_id)]}
    if user is not None and user.role != UserRole.ADMIN:
        allowed_ids = {a.account_id for a in service.list_accounts(owner_id=user.user_id)}
        orders = [o for o in service.list_orders() if o.account_id in allowed_ids]
        return {"orders": [o.model_dump(mode="json") for o in orders]}
    return {"orders": [o.model_dump(mode="json") for o in service.list_orders()]}


@router.post(
    "/orders",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    summary="Submit an idempotent simulated paper order (server-side risk checks enforced)",
)
def submit_order(
    payload: SubmitOrderRequest,
    user: TokenPayload | None = Depends(require_roles(*_TRADER_ROLES)),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    _assert_account_access(payload.account_id, service, user)
    try:
        order = service.submit_order(
            **payload.model_dump(),
            actor=user.user_id if user else "researcher",
        )
    except IdempotencyConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"order": order.model_dump(mode="json")}


@router.post(
    "/orders/{order_id}/fill",
    dependencies=[Depends(verify_api_key)],
    summary="Simulate a full or partial fill on an open paper order",
)
def fill_order(
    order_id: str,
    payload: SimulateFillRequest,
    user: TokenPayload | None = Depends(require_roles(*_TRADER_ROLES)),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    matching = next((o for o in service.list_orders() if o.order_id == order_id), None)
    if matching is None:
        raise HTTPException(status_code=404, detail=f"Order '{order_id}' not found")
    _assert_account_access(matching.account_id, service, user)
    try:
        fill = service.simulate_fill(
            order_id=order_id,
            fill_quantity=payload.fill_quantity,
            fill_price=payload.fill_price,
            actor=user.user_id if user else "simulator",
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"fill": fill.model_dump(mode="json")}


@router.post(
    "/orders/{order_id}/cancel",
    dependencies=[Depends(verify_api_key)],
    summary="Cancel an open or partially filled paper order",
)
def cancel_order(
    order_id: str,
    user: TokenPayload | None = Depends(require_roles(*_TRADER_ROLES)),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    matching = next((o for o in service.list_orders() if o.order_id == order_id), None)
    if matching is None:
        raise HTTPException(status_code=404, detail=f"Order '{order_id}' not found")
    _assert_account_access(matching.account_id, service, user)
    try:
        order = service.cancel_order(
            order_id,
            actor=user.user_id if user else "researcher",
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"order": order.model_dump(mode="json")}


@router.get("/fills", summary="List simulated fills (scoped to caller)")
def list_fills(
    account_id: str | None = Query(default=None),
    user: TokenPayload | None = Depends(get_optional_user),
    service: PaperTradingService = Depends(get_paper_service),
) -> dict:
    if account_id:
        _assert_account_access(account_id, service, user)
        return {"fills": [f.model_dump(mode="json") for f in service.list_fills(account_id)]}
    if user is not None and user.role != UserRole.ADMIN:
        allowed_ids = {a.account_id for a in service.list_accounts(owner_id=user.user_id)}
        fills = [f for f in service.list_fills() if f.account_id in allowed_ids]
        return {"fills": [f.model_dump(mode="json") for f in fills]}
    return {"fills": [f.model_dump(mode="json") for f in service.list_fills()]}
