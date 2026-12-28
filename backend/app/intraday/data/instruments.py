"""Independent intraday instrument master with historical identity preservation."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class SymbolChangeRecord(BaseModel):
    """Historical symbol change linked to a stable `instrument_id`."""

    old_symbol: str
    new_symbol: str
    effective_date: date
    reason: str = "symbol_rename"


class IntradayInstrument(BaseModel):
    """Stable instrument identity independent of symbol renames."""

    instrument_id: str  # e.g. "NSE:EQ:INE009A01021"
    exchange: str = "NSE"
    current_symbol: str
    listing_date: date
    delisting_date: date | None = None
    isin: str | None = None
    symbol_history: list[SymbolChangeRecord] = Field(default_factory=list)


class IntradayInstrumentMaster:
    """Lookup & historical identity resolver for intraday instruments."""

    def __init__(self) -> None:
        self._by_id: dict[str, IntradayInstrument] = {}

    def register(self, instrument: IntradayInstrument) -> None:
        self._by_id[instrument.instrument_id] = instrument

    def get(self, instrument_id: str) -> IntradayInstrument | None:
        return self._by_id.get(instrument_id)

    def resolve_instrument_id(self, exchange: str, symbol: str, as_of: date) -> str | None:
        """Resolve stable `instrument_id` using symbol history valid on `as_of`."""
        ex = exchange.strip().upper()
        sym = symbol.strip().upper()
        for inst in self._by_id.values():
            if inst.exchange.upper() != ex:
                continue
            if as_of < inst.listing_date:
                continue
            if inst.delisting_date is not None and as_of > inst.delisting_date:
                continue
            # Check historical symbol changes first
            active_symbol = inst.current_symbol.upper()
            for change in sorted(inst.symbol_history, key=lambda c: c.effective_date):
                if as_of < change.effective_date:
                    active_symbol = change.old_symbol.upper()
                    break
                active_symbol = change.new_symbol.upper()
            if active_symbol == sym:
                return inst.instrument_id
        return None
