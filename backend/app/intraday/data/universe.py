"""Historical point-in-time liquid universe membership for Track B intraday."""

from __future__ import annotations

from datetime import date, datetime

import pandas as pd

from app.intraday.data.timestamps import to_utc


class IntradayUniverseService:
    """Survivorship-bias-free historical universe lookup (e.g., liquid Nifty 100/200)."""

    def __init__(self, membership_df: pd.DataFrame) -> None:
        required = {"universe_name", "instrument_id", "effective_from", "effective_to"}
        missing = required - set(membership_df.columns)
        if missing:
            raise ValueError(f"Missing required universe columns: {sorted(missing)}")
        self._df = membership_df.copy()
        self._df["universe_name"] = self._df["universe_name"].astype(str).str.strip().str.upper()
        self._df["effective_from"] = pd.to_datetime(self._df["effective_from"], utc=True, errors="coerce")
        self._df["effective_to"] = pd.to_datetime(self._df["effective_to"], utc=True, errors="coerce")
        if "available_at" in self._df.columns:
            self._df["available_at"] = pd.to_datetime(self._df["available_at"], utc=True, errors="coerce")

    def get_members(
        self,
        universe_name: str,
        as_of: str | date | datetime | pd.Timestamp,
        *,
        enforce_availability: bool = True,
    ) -> list[str]:
        cutoff = to_utc(as_of)
        mask = (
            (self._df["universe_name"] == universe_name.strip().upper())
            & self._df["effective_from"].notna()
            & (self._df["effective_from"] <= cutoff)
            & (self._df["effective_to"].isna() | (self._df["effective_to"] > cutoff))
        )
        if enforce_availability and "available_at" in self._df.columns:
            mask &= self._df["available_at"].notna() & (self._df["available_at"] <= cutoff)
        return sorted(self._df.loc[mask, "instrument_id"].dropna().unique().tolist())
