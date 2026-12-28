"""Provider-independent data source adapter interfaces and configurable file adapters.

No unauthorized or undocumented exchange requests are made anywhere in this module.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from enum import StrEnum
from pathlib import Path
from typing import Literal

import pandas as pd
from pydantic import BaseModel, Field

from app.shared.data.pit import attach_pit_metadata
from app.shared.data.schemas import (
    DatasetPartition,
    MARKET_TIMEZONE,
    PARTITION_SPECS,
)
from app.shared.security_master.universe import SymbolMapper


class BarTimestampMode(StrEnum):
    """Explicit semantics describing what an OHLCV `timestamp` column represents."""

    BAR_START = "bar_start"
    BAR_END = "bar_end"
    DAILY_SESSION = "daily_session"
    UNKNOWN = "unknown"


class ColumnMappingConfig(BaseModel):
    """Declarative mapping from a provider's raw schema to the canonical schema."""

    provider_name: str
    source_id: str
    partition: DatasetPartition
    column_map: dict[str, str] = Field(default_factory=dict)
    source_timezone: str = MARKET_TIMEZONE
    bar_timestamp_mode: BarTimestampMode = BarTimestampMode.UNKNOWN
    symbol_aliases: dict[str, str] = Field(default_factory=dict)
    is_synthetic: bool = False


class DataSourceAdapter(ABC):
    """Base interface for all provider-independent dataset adapters."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Identifier of the upstream data provider."""

    @property
    @abstractmethod
    def source_id(self) -> str:
        """Unique source lineage identifier recorded on ingested rows."""

    @property
    @abstractmethod
    def partition(self) -> DatasetPartition:
        """Target canonical storage partition."""

    @abstractmethod
    def load(
        self,
        *,
        start: datetime | None = None,
        end: datetime | None = None,
        symbols: list[str] | None = None,
    ) -> pd.DataFrame:
        """Load and return data normalized to the canonical partition schema."""


# ---------------------------------------------------------------------------
# 8 Required Provider-Independent Domain Adapter Interfaces
# ---------------------------------------------------------------------------


class DailyOHLCVAdapter(DataSourceAdapter, ABC):
    """Interface 1: Daily historical stock OHLCV (Track A positional)."""

    @property
    def partition(self) -> DatasetPartition:
        return DatasetPartition.POSITIONAL_DAILY


class IntradayOHLCVAdapter(DataSourceAdapter, ABC):
    """Interface 2: Intraday 1-minute and 5-minute OHLCV (Track B intraday)."""

    def __init__(self, interval: Literal["1m", "5m"]) -> None:
        self.interval = interval

    @property
    def partition(self) -> DatasetPartition:
        return (
            DatasetPartition.INTRADAY_1M
            if self.interval == "1m"
            else DatasetPartition.INTRADAY_5M
        )


class Nifty500TRIAdapter(DataSourceAdapter, ABC):
    """Interface 3: Nifty 500 Total Return Index benchmark data."""

    @property
    def partition(self) -> DatasetPartition:
        return DatasetPartition.BENCHMARKS


class Nifty50Adapter(DataSourceAdapter, ABC):
    """Interface 4: Nifty 50 benchmark data."""

    @property
    def partition(self) -> DatasetPartition:
        return DatasetPartition.BENCHMARKS


class HistoricalConstituentsAdapter(DataSourceAdapter, ABC):
    """Interface 5: Point-in-time historical index constituents."""

    @property
    def partition(self) -> DatasetPartition:
        return DatasetPartition.UNIVERSE_MEMBERSHIP


class FundamentalsAdapter(DataSourceAdapter, ABC):
    """Interface 6: Point-in-time fundamental financial statements."""

    @property
    def partition(self) -> DatasetPartition:
        return DatasetPartition.FUNDAMENTALS


class CorporateActionsAdapter(DataSourceAdapter, ABC):
    """Interface 7: Corporate actions (splits, bonuses, dividends, adjustments)."""

    @property
    def partition(self) -> DatasetPartition:
        return DatasetPartition.CORPORATE_ACTIONS


class MacroVIXAdapter(DataSourceAdapter, ABC):
    """Interface 8: India VIX and macroeconomic indicators."""

    @property
    def partition(self) -> DatasetPartition:
        return DatasetPartition.MACRO_VIX


# ---------------------------------------------------------------------------
# Normalization & Concrete Configurable File Adapters (CSV & Parquet)
# ---------------------------------------------------------------------------


def _derive_ohlcv_availability(
    ts_utc: pd.Series,
    config: ColumnMappingConfig,
) -> pd.Series:
    """Derive point-in-time `available_at` (UTC) from OHLCV timestamps using explicit mode."""
    mode = config.bar_timestamp_mode
    if mode == BarTimestampMode.UNKNOWN:
        raise ValueError(
            "OHLCV dataset is missing an explicit 'available_at' column and "
            "'bar_timestamp_mode' is 'unknown'. Specify 'bar_start', 'bar_end', "
            "or 'daily_session' explicitly."
        )

    if mode == BarTimestampMode.BAR_END:
        return ts_utc.copy()

    if mode == BarTimestampMode.BAR_START:
        if config.partition == DatasetPartition.INTRADAY_1M:
            return ts_utc + timedelta(minutes=1)
        if config.partition == DatasetPartition.INTRADAY_5M:
            return ts_utc + timedelta(minutes=5)
        raise ValueError(
            f"'bar_start' mode is only valid for intraday bar partitions, "
            f"got '{config.partition.value}'."
        )

    if mode == BarTimestampMode.DAILY_SESSION:
        # Daily closing prices are not available until NSE regular session close (15:30 IST).
        if config.partition in (
            DatasetPartition.INTRADAY_1M,
            DatasetPartition.INTRADAY_5M,
        ):
            raise ValueError(
                "'daily_session' mode is invalid for intraday bar partitions."
            )
        ist_dates = ts_utc.dt.tz_convert(MARKET_TIMEZONE).dt.strftime("%Y-%m-%d")
        session_close_ist = pd.to_datetime(
            ist_dates + " 15:30:00", errors="coerce"
        ).dt.tz_localize(MARKET_TIMEZONE)
        return session_close_ist.dt.tz_convert("UTC")

    raise ValueError(f"Unsupported bar_timestamp_mode: {mode}")


def _extract_timezone_offsets(raw_series: pd.Series) -> set[str]:
    """Extract distinct explicit timezone offset strings from raw object/string values."""
    offsets: set[str] = set()
    for val in raw_series.dropna().astype(str):
        try:
            ts = pd.Timestamp(val)
        except Exception:
            continue
        if ts.tzinfo is not None:
            offset = ts.utcoffset()
            if offset is not None:
                offsets.add(str(offset))
    return offsets


def _normalize_dataframe(
    raw_df: pd.DataFrame,
    config: ColumnMappingConfig,
) -> pd.DataFrame:
    """Rename provider columns, normalize timestamps to UTC, and attach PIT columns."""
    spec = PARTITION_SPECS[config.partition]
    df = raw_df.copy()

    if config.column_map:
        df = df.rename(columns=config.column_map)

    if config.symbol_aliases and spec.symbol_column and spec.symbol_column in df.columns:
        mapper = SymbolMapper(config.symbol_aliases)
        df[spec.symbol_column] = mapper.normalize_series(df[spec.symbol_column])
    elif spec.symbol_column and spec.symbol_column in df.columns:
        df[spec.symbol_column] = df[spec.symbol_column].astype(str).str.strip().str.upper()

    has_explicit_available_at = "available_at" in df.columns and df["available_at"].notna().any()
    mixed_tz_detected: list[str] = []

    for ts_col in (
        "timestamp",
        "observation_date",
        "event_date",
        "available_at",
        "ex_date",
        "effective_from",
        "effective_to",
    ):
        if ts_col not in df.columns:
            continue
        raw_col = df[ts_col]
        if pd.api.types.is_object_dtype(raw_col) or pd.api.types.is_string_dtype(raw_col):
            offsets = _extract_timezone_offsets(raw_col)
            if len(offsets) > 1:
                mixed_tz_detected.append(ts_col)
                # Preserve raw column values so validation can report mixed timezone offsets.
                continue
        parsed = pd.to_datetime(raw_col, errors="coerce")
        if pd.api.types.is_datetime64_any_dtype(parsed):
            if getattr(parsed.dt, "tz", None) is None:
                parsed = parsed.dt.tz_localize(
                    config.source_timezone, ambiguous="NaT", nonexistent="NaT"
                )
            df[ts_col] = parsed.dt.tz_convert("UTC")
        else:
            df[ts_col] = parsed

    if mixed_tz_detected:
        df.attrs["mixed_timezone_columns"] = mixed_tz_detected

    # Derive explicit OHLCV availability only when provider did not supply `available_at`.
    if (
        spec.is_ohlcv
        and not has_explicit_available_at
        and "timestamp" in df.columns
        and pd.api.types.is_datetime64_any_dtype(df["timestamp"])
    ):
        df["available_at"] = _derive_ohlcv_availability(df["timestamp"], config)

    df = attach_pit_metadata(
        df,
        source_id=config.source_id,
        observation_date_col="timestamp" if "timestamp" in df.columns else None,
        event_date_col="ex_date" if "ex_date" in df.columns else None,
        available_at_col="available_at" if "available_at" in df.columns else None,
    )
    return df


def _apply_filters(
    df: pd.DataFrame,
    config: ColumnMappingConfig,
    *,
    start: datetime | None,
    end: datetime | None,
    symbols: list[str] | None,
) -> pd.DataFrame:
    spec = PARTITION_SPECS[config.partition]
    filtered = df
    ts_col = spec.timestamp_column
    if ts_col in filtered.columns:
        if start is not None:
            start_utc = pd.Timestamp(start)
            if start_utc.tzinfo is None:
                start_utc = start_utc.tz_localize("UTC")
            else:
                start_utc = start_utc.tz_convert("UTC")
            filtered = filtered.loc[filtered[ts_col] >= start_utc]
        if end is not None:
            end_utc = pd.Timestamp(end)
            if end_utc.tzinfo is None:
                end_utc = end_utc.tz_localize("UTC")
            else:
                end_utc = end_utc.tz_convert("UTC")
            filtered = filtered.loc[filtered[ts_col] <= end_utc]
    if symbols and spec.symbol_column and spec.symbol_column in filtered.columns:
        wanted = {s.strip().upper() for s in symbols}
        filtered = filtered.loc[filtered[spec.symbol_column].isin(wanted)]
    return filtered.reset_index(drop=True)


class CSVFileAdapter(DataSourceAdapter):
    """Configurable CSV file adapter normalizing any provider schema."""

    def __init__(self, file_path: Path, config: ColumnMappingConfig) -> None:
        self.file_path = Path(file_path)
        self.config = config

    @property
    def provider_name(self) -> str:
        return self.config.provider_name

    @property
    def source_id(self) -> str:
        return self.config.source_id

    @property
    def partition(self) -> DatasetPartition:
        return self.config.partition

    def load(
        self,
        *,
        start: datetime | None = None,
        end: datetime | None = None,
        symbols: list[str] | None = None,
    ) -> pd.DataFrame:
        raw_df = pd.read_csv(self.file_path)
        normalized = _normalize_dataframe(raw_df, self.config)
        return _apply_filters(normalized, self.config, start=start, end=end, symbols=symbols)


class ParquetFileAdapter(DataSourceAdapter):
    """Configurable Parquet file adapter normalizing any provider schema."""

    def __init__(self, file_path: Path, config: ColumnMappingConfig) -> None:
        self.file_path = Path(file_path)
        self.config = config

    @property
    def provider_name(self) -> str:
        return self.config.provider_name

    @property
    def source_id(self) -> str:
        return self.config.source_id

    @property
    def partition(self) -> DatasetPartition:
        return self.config.partition

    def load(
        self,
        *,
        start: datetime | None = None,
        end: datetime | None = None,
        symbols: list[str] | None = None,
    ) -> pd.DataFrame:
        raw_df = pd.read_parquet(self.file_path)
        normalized = _normalize_dataframe(raw_df, self.config)
        return _apply_filters(normalized, self.config, start=start, end=end, symbols=symbols)


class AdapterRegistry:
    """Registry mapping logical adapter names to configured DataSourceAdapter instances."""

    def __init__(self) -> None:
        self._adapters: dict[str, DataSourceAdapter] = {}

    def register(self, name: str, adapter: DataSourceAdapter) -> None:
        key = name.strip().lower()
        if not key:
            raise ValueError("Adapter name must be non-empty.")
        self._adapters[key] = adapter

    def get(self, name: str) -> DataSourceAdapter:
        key = name.strip().lower()
        if key not in self._adapters:
            raise KeyError(f"Adapter '{name}' is not registered.")
        return self._adapters[key]

    def list_names(self) -> list[str]:
        return sorted(self._adapters.keys())
