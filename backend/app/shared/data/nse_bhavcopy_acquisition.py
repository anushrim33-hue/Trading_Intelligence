"""Reproducible, immutable NSE daily equity bhavcopy acquisition & reconciliation (Phase 11.7).

Provides:
- Expected NSE trading-session URL builder for both LEGACY_13COL (< 2024-07-08)
  and CM_UDIFF_34COL (>= 2024-07-08) official nsearchives.nseindia.com endpoints.
- Atomic, immutable raw archive writer (never overwrites existing file with different bytes).
- ZIP integrity and inner CSV filename validation.
- Duplicate/conflict hash comparison.
- Resumable manifest-backed acquisition status ledger.
- ISIN-level coverage and Nifty 500 TRI alignment helpers.

Never bypasses CAPTCHA, anti-bot protections, authentication, or access restrictions.
Never fabricates missing observations or marks failed downloads as acquired.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from backend.app.shared.data.bhavcopy_normalizer import (
    BhavcopyFormat,
    NormalizedBhavcopyResult,
    normalize_bhavcopy_zip,
)

SCHEMA_TRANSITION_DATE = "2024-07-08"
MONTH_ABBR = [
    "", "JAN", "FEB", "MAR", "APR", "MAY", "JUN",
    "JUL", "AUG", "SEP", "OCT", "NOV", "DEC",
]


class AcquisitionStatus(StrEnum):
    ACQUIRED_AND_VERIFIED = "ACQUIRED_AND_VERIFIED"
    DUPLICATE_VERIFIED = "DUPLICATE_VERIFIED"
    CONFLICT_HASH_MISMATCH = "CONFLICT_HASH_MISMATCH"
    ZIP_INVALID = "ZIP_INVALID"
    SCHEMA_INVALID = "SCHEMA_INVALID"
    MISSING = "MISSING"
    NOT_ACCESSIBLE = "NOT_ACCESSIBLE"
    FAILED = "FAILED"


class SessionCalendarEntry(BaseModel):
    trading_date: str
    year: int
    weekday: str
    session_type: str  # REGULAR_SESSION | WEEKEND_SPECIAL_OR_MUHURAT
    source_name: str
    source_url: str
    verification_status: str


class RawFileRecord(BaseModel):
    trading_date: str | None
    year: int | None
    original_filename: str
    relative_path: str
    archive_group: str  # pilot_20_sessions | identity_evidence | daily_bhavcopy
    source_url: str
    source_type: str
    byte_size: int
    sha256: str
    download_or_indexed_utc: str
    zip_validation_status: str
    inner_filename: str | None = None
    inner_file_validation_status: str
    schema_format: str | None = None
    total_raw_rows: int = 0
    clean_rows_count: int = 0
    quarantined_rows_count: int = 0
    duplicate_key_count: int = 0
    series_counts: dict[str, int] = Field(default_factory=dict)
    acquisition_status: AcquisitionStatus


def expected_bhavcopy_spec(trading_date: str) -> dict[str, str]:
    """Return official NSE filename, inner CSV name, format, and URL for a YYYY-MM-DD date."""
    dt = datetime.strptime(trading_date, "%Y-%m-%d")
    if trading_date >= SCHEMA_TRANSITION_DATE:
        yyyymmdd = dt.strftime("%Y%m%d")
        inner = f"BhavCopy_NSE_CM_0_0_0_{yyyymmdd}_F_0000.csv"
        fname = f"{inner}.zip"
        url = f"https://nsearchives.nseindia.com/content/cm/{fname}"
        fmt = BhavcopyFormat.CM_UDIFF_34COL.value
    else:
        mon = MONTH_ABBR[dt.month]
        dd = dt.strftime("%d")
        yyyy = dt.strftime("%Y")
        inner = f"cm{dd}{mon}{yyyy}bhav.csv"
        fname = f"{inner}.zip"
        url = f"https://nsearchives.nseindia.com/content/historical/EQUITIES/{yyyy}/{mon}/{fname}"
        fmt = BhavcopyFormat.LEGACY_13COL.value
    return {
        "trading_date": trading_date,
        "format": fmt,
        "filename": fname,
        "inner_filename": inner,
        "url": url,
    }


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_zip_bytes(data: bytes, expected_inner: str | None = None) -> tuple[bool, str | None, str]:
    """Verify ZIP integrity and optionally inner CSV filename."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            bad_member = zf.testzip()
            if bad_member is not None:
                return False, None, f"CORRUPT_MEMBER:{bad_member}"
            names = zf.namelist()
            if not names:
                return False, None, "EMPTY_ZIP"
            inner = names[0]
            if expected_inner and inner.lower() != expected_inner.lower():
                return True, inner, f"INNER_NAME_MISMATCH:expected={expected_inner},got={inner}"
            return True, inner, "PASS"
    except zipfile.BadZipFile:
        return False, None, "BAD_ZIP_FILE"


def write_immutable_zip(target_path: Path, data: bytes) -> tuple[AcquisitionStatus, str]:
    """Atomically write bytes to target_path; never overwrite existing file with different hash."""
    new_hash = sha256_bytes(data)
    if target_path.exists():
        existing_hash = sha256_bytes(target_path.read_bytes())
        if existing_hash == new_hash:
            return AcquisitionStatus.DUPLICATE_VERIFIED, new_hash
        return AcquisitionStatus.CONFLICT_HASH_MISMATCH, existing_hash

    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_suffix(target_path.suffix + ".tmp")
    tmp_path.write_bytes(data)
    os.replace(tmp_path, target_path)
    return AcquisitionStatus.ACQUIRED_AND_VERIFIED, new_hash


def load_tri_calendar(tri_dir: Path) -> tuple[list[SessionCalendarEntry], dict[str, float]]:
    """Build expected NSE trading-session ledger from verified Phase 11.6 10-year TRI CSVs."""
    entries: list[SessionCalendarEntry] = []
    tri_values: dict[str, float] = {}
    seen_dates: set[str] = set()

    for csv_path in sorted(tri_dir.glob("NIFTY_500_Historical_TR_0101*.csv")):
        text = csv_path.read_text(encoding="utf-8-sig")
        reader = csv.DictReader(text.splitlines())
        for raw in reader:
            clean = {k.strip(): (v.strip() if isinstance(v, str) else "") for k, v in raw.items() if k}
            if not any(clean.values()):
                continue
            dt_obj = datetime.strptime(clean["Date"], "%d %b %Y")
            dt_iso = dt_obj.strftime("%Y-%m-%d")
            if dt_iso in seen_dates:
                continue
            seen_dates.add(dt_iso)
            weekday = dt_obj.strftime("%A")
            session_type = (
                "WEEKEND_SPECIAL_OR_MUHURAT"
                if dt_obj.weekday() >= 5
                else "REGULAR_SESSION"
            )
            entries.append(
                SessionCalendarEntry(
                    trading_date=dt_iso,
                    year=dt_obj.year,
                    weekday=weekday,
                    session_type=session_type,
                    source_name=csv_path.name,
                    source_url="https://www.niftyindices.com/reports/historical-data",
                    verification_status="VERIFIED_BY_OFFICIAL_NIFTY_500_TRI",
                )
            )
            tri_values[dt_iso] = float(clean["Total Returns Index"])

    entries.sort(key=lambda e: e.trading_date)
    return entries, tri_values


def inspect_and_normalize_archive_zip(
    zip_path: Path,
    root: Path,
    archive_group: str,
) -> tuple[RawFileRecord, NormalizedBhavcopyResult | None]:
    """Validate ZIP integrity, normalize schema, and build immutable provenance record."""
    raw_bytes = zip_path.read_bytes()
    sha = sha256_bytes(raw_bytes)
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rel = str(zip_path.relative_to(root)).replace("\\", "/")

    ok, inner, zip_msg = verify_zip_bytes(raw_bytes)
    if not ok:
        rec = RawFileRecord(
            trading_date=None,
            year=None,
            original_filename=zip_path.name,
            relative_path=rel,
            archive_group=archive_group,
            source_url="https://www.nseindia.com/all-reports",
            source_type="OFFICIAL_NSE_CM_BHAVCOPY_ZIP",
            byte_size=len(raw_bytes),
            sha256=sha,
            download_or_indexed_utc=now_utc,
            zip_validation_status=zip_msg,
            inner_filename=inner,
            inner_file_validation_status="SKIPPED_BAD_ZIP",
            acquisition_status=AcquisitionStatus.ZIP_INVALID,
        )
        return rec, None

    try:
        norm = normalize_bhavcopy_zip(zip_path)
    except Exception as exc:
        rec = RawFileRecord(
            trading_date=None,
            year=None,
            original_filename=zip_path.name,
            relative_path=rel,
            archive_group=archive_group,
            source_url="https://www.nseindia.com/all-reports",
            source_type="OFFICIAL_NSE_CM_BHAVCOPY_ZIP",
            byte_size=len(raw_bytes),
            sha256=sha,
            download_or_indexed_utc=now_utc,
            zip_validation_status="PASS",
            inner_filename=inner,
            inner_file_validation_status=f"SCHEMA_ERROR:{type(exc).__name__}",
            acquisition_status=AcquisitionStatus.SCHEMA_INVALID,
        )
        return rec, None

    trade_date = norm.clean_rows[0].trade_date if norm.clean_rows else None
    year = int(trade_date[:4]) if trade_date else None
    spec_url = expected_bhavcopy_spec(trade_date)["url"] if trade_date else "https://www.nseindia.com/all-reports"
    rec = RawFileRecord(
        trading_date=trade_date,
        year=year,
        original_filename=zip_path.name,
        relative_path=rel,
        archive_group=archive_group,
        source_url=spec_url,
        source_type="OFFICIAL_NSE_CM_BHAVCOPY_ZIP",
        byte_size=len(raw_bytes),
        sha256=sha,
        download_or_indexed_utc=now_utc,
        zip_validation_status="PASS",
        inner_filename=inner,
        inner_file_validation_status="PASS",
        schema_format=norm.source_format.value,
        total_raw_rows=norm.total_raw_rows,
        clean_rows_count=norm.clean_rows_count,
        quarantined_rows_count=norm.quarantined_rows_count,
        duplicate_key_count=norm.duplicate_key_count,
        series_counts=norm.series_counts,
        acquisition_status=AcquisitionStatus.ACQUIRED_AND_VERIFIED,
    )
    return rec, norm


def build_isin_coverage(
    normalized_results: list[NormalizedBhavcopyResult],
    acquired_dates_sorted: list[str],
) -> list[dict[str, Any]]:
    """Compute ISIN-primary security-level coverage across normalized sessions."""
    total_acquired = len(acquired_dates_sorted)
    by_isin: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "dates": set(),
            "series": Counter(),
            "symbols": set(),
            "quarantined_count": 0,
        }
    )

    for res in normalized_results:
        for row in res.clean_rows:
            entry = by_isin[row.isin]
            entry["dates"].add(row.trade_date)
            entry["series"][row.series] += 1
            entry["symbols"].add(row.symbol)
        for q in res.quarantined_rows:
            if q.raw_isin:
                by_isin[q.raw_isin.upper()]["quarantined_count"] += 1

    rows_out: list[dict[str, Any]] = []
    for isin in sorted(by_isin.keys()):
        e = by_isin[isin]
        obs_dates = sorted(e["dates"])
        if not obs_dates:
            continue
        obs_count = len(obs_dates)
        missing_in_acquired = total_acquired - obs_count
        series_str = ";".join(f"{k}:{v}" for k, v in sorted(e["series"].items()))
        syms = sorted(e["symbols"])
        rows_out.append(
            {
                "isin": isin,
                "first_observed_date": obs_dates[0],
                "last_observed_date": obs_dates[-1],
                "observed_sessions": obs_count,
                "missing_sessions_within_acquired": missing_in_acquired,
                "series_distribution": series_str,
                "symbol_count": len(syms),
                "symbols": ";".join(syms),
                "has_symbol_transition": len(syms) > 1,
                "quarantined_rows": e["quarantined_count"],
                "data_quality_status": "CLEAN" if e["quarantined_count"] == 0 else "HAS_QUARANTINED_ROWS",
            }
        )
    return rows_out


def align_with_tri(
    acquired_dates: set[str],
    tri_values: dict[str, float],
) -> dict[str, Any]:
    """Compare acquired NSE trading dates against official Nifty 500 TRI dates without forward-filling."""
    tri_dates = set(tri_values.keys())
    matched = sorted(acquired_dates & tri_dates)
    missing_nse_on_tri = sorted(tri_dates - acquired_dates)
    unexpected_nse_not_in_tri = sorted(acquired_dates - tri_dates)
    return {
        "tri_total_dates": len(tri_dates),
        "acquired_nse_unique_dates": len(acquired_dates),
        "matched_dates_count": len(matched),
        "missing_nse_dates_count": len(missing_nse_on_tri),
        "unexpected_nse_dates_not_in_tri_count": len(unexpected_nse_not_in_tri),
        "unexpected_nse_dates_not_in_tri": unexpected_nse_not_in_tri,
        "coverage_pct_of_tri": round(100.0 * len(matched) / len(tri_dates), 2) if tri_dates else 0.0,
    }
