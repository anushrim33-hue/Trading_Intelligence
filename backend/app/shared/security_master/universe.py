"""Security master symbol mapping and point-in-time historical universe membership."""

from __future__ import annotations

from datetime import date, datetime

import pandas as pd

from app.shared.data.pit import ensure_utc_timestamp


class SymbolMapper:
    """Canonical symbol normalization and historical alias mapping."""

    def __init__(self, aliases: dict[str, str] | None = None) -> None:
        self._aliases: dict[str, str] = {
            k.strip().upper(): v.strip().upper()
            for k, v in (aliases or {}).items()
        }

    def normalize(self, symbol: str) -> str:
        cleaned = symbol.strip().upper()
        return self._aliases.get(cleaned, cleaned)

    def normalize_series(self, symbols: pd.Series) -> pd.Series:
        return symbols.astype(str).map(self.normalize)

    def is_valid_symbol(self, symbol: str, allowed_symbols: set[str]) -> bool:
        return self.normalize(symbol) in {s.strip().upper() for s in allowed_symbols}


class UniverseMembershipService:
    """Point-in-time historical index constituent lookup.

    Prevents survivorship bias by matching `[effective_from, effective_to)`
    and optionally respecting `available_at <= as_of`.
    """

    def __init__(self, membership_df: pd.DataFrame) -> None:
        required = {"index_name", "symbol", "effective_from", "effective_to"}
        missing = required - set(membership_df.columns)
        if missing:
            raise ValueError(
                f"Universe membership DataFrame missing required columns: {sorted(missing)}"
            )
        self._df = membership_df.copy()
        self._df["index_name"] = self._df["index_name"].astype(str).str.strip().str.upper()
        self._df["symbol"] = self._df["symbol"].astype(str).str.strip().str.upper()
        self._df["effective_from"] = pd.to_datetime(
            self._df["effective_from"], utc=True, errors="coerce"
        )
        self._df["effective_to"] = pd.to_datetime(
            self._df["effective_to"], utc=True, errors="coerce"
        )
        if "available_at" in self._df.columns:
            self._df["available_at"] = pd.to_datetime(
                self._df["available_at"], utc=True, errors="coerce"
            )

    def get_constituents(
        self,
        index_name: str,
        as_of: str | date | datetime | pd.Timestamp,
        *,
        enforce_availability: bool = True,
    ) -> list[str]:
        """Return sorted constituent symbols belonging to `index_name` at `as_of`."""
        target_index = index_name.strip().upper()
        cutoff = ensure_utc_timestamp(as_of)

        mask = (
            (self._df["index_name"] == target_index)
            & self._df["effective_from"].notna()
            & (self._df["effective_from"] <= cutoff)
            & (self._df["effective_to"].isna() | (self._df["effective_to"] > cutoff))
        )
        if enforce_availability and "available_at" in self._df.columns:
            mask &= self._df["available_at"].notna() & (self._df["available_at"] <= cutoff)

        symbols = sorted(self._df.loc[mask, "symbol"].dropna().unique().tolist())
        return symbols

    def is_member(
        self,
        index_name: str,
        symbol: str,
        as_of: str | date | datetime | pd.Timestamp,
        *,
        enforce_availability: bool = True,
    ) -> bool:
        """Check whether `symbol` was a constituent of `index_name` at `as_of`."""
        return symbol.strip().upper() in set(
            self.get_constituents(
                index_name=index_name,
                as_of=as_of,
                enforce_availability=enforce_availability,
            )
        )
