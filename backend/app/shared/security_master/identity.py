"""Research-grade ISIN-keyed security identity reconciliation layer (Phase 11.2).

Strict rules enforced:
- ISIN is the primary security identifier; different ISINs are NEVER merged solely
  because they share a ticker symbol.
- Historical validity intervals use half-open `[effective_from, effective_to)` dates.
- Rejects duplicate mappings and overlapping validity windows.
- Distinguishes observed facts (same-ISIN ticker change) from unresolved cases
  (multi-ISIN ticker transitions pending official corporate-action records).
- Never invents corporate actions, split ratios, or delisting events.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

import pandas as pd
from pydantic import BaseModel

ResolutionStatus = Literal[
    "CONFIRMED_SINGLE_IDENTITY",
    "CONFIRMED_TICKER_CHANGE_SAME_ISIN",
    "UNRESOLVED_ISIN_CHANGE",
]


class IdentityMappingRecord(BaseModel):
    isin: str
    symbol: str
    effective_from: date
    effective_to: date | None  # exclusive upper bound; None means open-ended
    instrument_name: str | None = None
    observed_sessions: int = 0
    resolution_status: ResolutionStatus = "CONFIRMED_SINGLE_IDENTITY"


class SecurityIdentityRegistry:
    """Validated, dated ISIN <-> symbol mapping history using half-open intervals."""

    def __init__(self, records: list[IdentityMappingRecord]) -> None:
        self._records = sorted(
            records,
            key=lambda r: (r.isin, r.effective_from, r.symbol),
        )
        self._validate()

    def _validate(self) -> None:
        seen_keys: set[tuple[str, str, date]] = set()
        by_isin: dict[str, list[IdentityMappingRecord]] = {}
        by_symbol: dict[str, list[IdentityMappingRecord]] = {}

        for rec in self._records:
            if not rec.isin.strip() or not rec.symbol.strip():
                raise ValueError("ISIN and symbol must be non-empty.")
            if rec.effective_to is not None and rec.effective_to <= rec.effective_from:
                raise ValueError(
                    f"Invalid interval for {rec.isin}/{rec.symbol}: "
                    f"effective_to ({rec.effective_to}) must be > effective_from ({rec.effective_from})."
                )
            key = (rec.isin, rec.symbol, rec.effective_from)
            if key in seen_keys:
                raise ValueError(f"Duplicate identity mapping detected: {key}")
            seen_keys.add(key)
            by_isin.setdefault(rec.isin, []).append(rec)
            by_symbol.setdefault(rec.symbol, []).append(rec)

        for label, group_map in (("ISIN", by_isin), ("symbol", by_symbol)):
            for ident, recs in group_map.items():
                ordered = sorted(recs, key=lambda r: r.effective_from)
                for prev, curr in zip(ordered, ordered[1:]):
                    if prev.effective_to is None or prev.effective_to > curr.effective_from:
                        raise ValueError(
                            f"Overlapping validity period for {label} '{ident}': "
                            f"[{prev.effective_from}, {prev.effective_to}) overlaps "
                            f"[{curr.effective_from}, {curr.effective_to})."
                        )

    @property
    def records(self) -> list[IdentityMappingRecord]:
        return list(self._records)

    def lookup_symbol_by_isin(self, isin: str, as_of: date) -> str | None:
        target = isin.strip().upper()
        for rec in self._records:
            if rec.isin != target:
                continue
            if rec.effective_from <= as_of and (rec.effective_to is None or as_of < rec.effective_to):
                return rec.symbol
        return None

    def lookup_isin_by_symbol(self, symbol: str, as_of: date) -> str | None:
        target = symbol.strip().upper()
        for rec in self._records:
            if rec.symbol != target:
                continue
            if rec.effective_from <= as_of and (rec.effective_to is None or as_of < rec.effective_to):
                return rec.isin
        return None


def _next_day_after(d: date) -> date:
    return date.fromordinal(d.toordinal() + 1)


def detect_identifier_anomalies(panel_df: pd.DataFrame) -> dict[str, dict]:
    """Identify same-ISIN ticker changes and unresolved multi-ISIN ticker transitions."""
    required = {"TradDt", "ISIN", "TckrSymb"}
    missing = required - set(panel_df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df = panel_df.copy()
    df["TradDt"] = pd.to_datetime(df["TradDt"]).dt.date
    df["ISIN"] = df["ISIN"].astype(str).str.strip().str.upper()
    df["TckrSymb"] = df["TckrSymb"].astype(str).str.strip().str.upper()

    multi_symbol_isins: dict[str, list[str]] = {}
    for isin, grp in df.groupby("ISIN"):
        syms = sorted(grp["TckrSymb"].unique().tolist())
        if len(syms) > 1:
            multi_symbol_isins[str(isin)] = syms

    multi_isin_symbols: dict[str, list[str]] = {}
    for sym, grp in df.groupby("TckrSymb"):
        isins = sorted(grp["ISIN"].unique().tolist())
        if len(isins) > 1:
            multi_isin_symbols[str(sym)] = isins

    return {
        "multi_symbol_isins": multi_symbol_isins,
        "multi_isin_symbols": multi_isin_symbols,
    }


def build_identity_history(panel_df: pd.DataFrame) -> SecurityIdentityRegistry:
    """Build a dated, non-overlapping SecurityIdentityRegistry from daily bhavcopy rows.

    Never merges different ISINs sharing the same ticker symbol.
    """
    anomalies = detect_identifier_anomalies(panel_df)
    multi_sym_isins = set(anomalies["multi_symbol_isins"].keys())
    multi_isin_syms = set(anomalies["multi_isin_symbols"].keys())

    df = panel_df.copy()
    df["TradDt"] = pd.to_datetime(df["TradDt"]).dt.date
    df["ISIN"] = df["ISIN"].astype(str).str.strip().str.upper()
    df["TckrSymb"] = df["TckrSymb"].astype(str).str.strip().str.upper()
    has_name = "FinInstrmNm" in df.columns

    records: list[IdentityMappingRecord] = []
    # Build contiguous runs per (ISIN, TckrSymb) in chronological order
    for isin, grp in df.sort_values("TradDt").groupby("ISIN", sort=True):
        grp = grp.sort_values("TradDt")
        run_sym: str | None = None
        run_start: date | None = None
        run_last: date | None = None
        run_name: str | None = None
        run_count = 0

        def _flush() -> None:
            if run_sym is None or run_start is None or run_last is None:
                return
            if run_sym in multi_isin_syms:
                status: ResolutionStatus = "UNRESOLVED_ISIN_CHANGE"
            elif isin in multi_sym_isins:
                status = "CONFIRMED_TICKER_CHANGE_SAME_ISIN"
            else:
                status = "CONFIRMED_SINGLE_IDENTITY"
            records.append(
                IdentityMappingRecord(
                    isin=str(isin),
                    symbol=run_sym,
                    effective_from=run_start,
                    effective_to=_next_day_after(run_last),
                    instrument_name=run_name,
                    observed_sessions=run_count,
                    resolution_status=status,
                )
            )

        for _, row in grp.iterrows():
            sym = str(row["TckrSymb"])
            dt = row["TradDt"]
            nm = str(row["FinInstrmNm"]).strip() if has_name and pd.notna(row["FinInstrmNm"]) else None
            if sym != run_sym:
                _flush()
                run_sym = sym
                run_start = dt
                run_last = dt
                run_name = nm
                run_count = 1
            else:
                run_last = dt
                run_count += 1
        _flush()

    return SecurityIdentityRegistry(records)


def classify_missing_observations(
    panel_df: pd.DataFrame,
    trading_dates: list[date],
) -> pd.DataFrame:
    """Classify partial-window ISINs neutrally without assuming missing data is an error."""
    if not trading_dates:
        return pd.DataFrame(
            columns=["isin", "observed_sessions", "missing_sessions", "classification"]
        )
    ordered = sorted(set(trading_dates))
    start_dt, end_dt = ordered[0], ordered[-1]
    total_sessions = len(ordered)

    df = panel_df.copy()
    df["TradDt"] = pd.to_datetime(df["TradDt"]).dt.date
    df["ISIN"] = df["ISIN"].astype(str).str.strip().str.upper()

    rows = []
    for isin, grp in df.groupby("ISIN", sort=True):
        obs_dates = set(grp["TradDt"].unique().tolist())
        n_obs = len(obs_dates)
        if n_obs == total_sessions:
            continue
        first_dt = min(obs_dates)
        last_dt = max(obs_dates)
        if first_dt > start_dt and last_dt < end_dt:
            cls = "PARTIAL_INTERNAL_WINDOW_UNVERIFIED"
        elif first_dt > start_dt:
            cls = "FIRST_APPEARED_AFTER_START"
        elif last_dt < end_dt:
            cls = "ABSENT_AT_WINDOW_END"
        else:
            cls = "INTERMITTENT_GAP"
        rows.append(
            {
                "isin": str(isin),
                "observed_sessions": n_obs,
                "missing_sessions": total_sessions - n_obs,
                "classification": cls,
            }
        )
    return pd.DataFrame(rows)
