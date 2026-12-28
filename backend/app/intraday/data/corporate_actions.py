"""Corporate action metadata & provenance store for Track B intraday instruments."""

from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel


class CorporateActionType(StrEnum):
    """Supported corporate action event types."""

    SPLIT = "split"
    BONUS = "bonus"
    DIVIDEND = "dividend"
    SYMBOL_CHANGE = "symbol_change"
    MERGER = "merger"
    DELISTING = "delisting"


class IntradayCorporateAction(BaseModel):
    """Provenance-tracked corporate action metadata linked to a stable `instrument_id`.

    Note: Phase 5 implements metadata storage only; intraday price-adjustment
    calculations are not implemented yet.
    """

    instrument_id: str
    action_type: CorporateActionType
    ex_date: date
    announcement_date: date | None = None
    available_at: datetime | None = None
    adjustment_factor: float | None = None
    source_id: str
    details: str = ""
