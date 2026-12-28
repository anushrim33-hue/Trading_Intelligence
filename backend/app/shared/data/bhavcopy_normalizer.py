"""Dual-format NSE daily equity bhavcopy canonical normalizer & validator (Phase 11.6).

Supports:
- Legacy 13-column CSV (pre-2024-07-08, e.g. cmDDMMMYYYYbhav.csv.zip)
- CM-UDiFF 34-column CSV (post-2024-07-08, e.g. BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip)

Never modifies raw files. Preserves EQ, BE, BZ, and all other series distinctly.
Quarantines invalid records with explicit error reasons.
"""

from __future__ import annotations

import csv
import hashlib
import io
import zipfile
from collections import Counter
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class BhavcopyFormat(StrEnum):
    LEGACY_13COL = "LEGACY_13COL"
    CM_UDIFF_34COL = "CM_UDIFF_34COL"


class CanonicalBhavcopyRow(BaseModel):
    trade_date: str
    isin: str
    symbol: str
    series: str
    open: float
    high: float
    low: float
    close: float
    prev_close: float
    last_price: float | None = None
    vwap: float | None = None
    volume: float
    turnover: float
    trades: int | None = None
    source_format: BhavcopyFormat
    source_file: str
    source_sha256: str


class QuarantinedBhavcopyRow(BaseModel):
    row_number: int
    reason: str
    raw_symbol: str = ""
    raw_isin: str = ""
    raw_series: str = ""


class NormalizedBhavcopyResult(BaseModel):
    source_file: str
    source_sha256: str
    source_format: BhavcopyFormat
    total_raw_rows: int
    clean_rows_count: int
    quarantined_rows_count: int
    duplicate_key_count: int
    series_counts: dict[str, int] = Field(default_factory=dict)
    clean_rows: list[CanonicalBhavcopyRow] = Field(default_factory=list)
    quarantined_rows: list[QuarantinedBhavcopyRow] = Field(default_factory=list)


LEGACY_REQUIRED = {
    "SYMBOL", "SERIES", "OPEN", "HIGH", "LOW", "CLOSE", "PREVCLOSE",
    "TOTTRDQTY", "TOTTRDVAL", "TIMESTAMP", "ISIN",
}
UDIFF_REQUIRED = {
    "TradDt", "ISIN", "TckrSymb", "SctySrs", "OpnPric", "HghPric",
    "LwPric", "ClsPric", "PrvsClsgPric", "TtlTradgVol", "TtlTrfVal",
}


def detect_bhavcopy_format(headers: list[str]) -> BhavcopyFormat:
    clean = {h.strip() for h in headers if h and h.strip()}
    if UDIFF_REQUIRED.issubset(clean):
        return BhavcopyFormat.CM_UDIFF_34COL
    if LEGACY_REQUIRED.issubset(clean):
        return BhavcopyFormat.LEGACY_13COL
    raise ValueError(f"Unrecognized NSE bhavcopy schema. Headers sample: {sorted(clean)[:15]}")


def _parse_trade_date(raw_date: str, fmt: BhavcopyFormat) -> str:
    s = raw_date.strip()
    if fmt == BhavcopyFormat.CM_UDIFF_34COL:
        return datetime.strptime(s, "%Y-%m-%d").strftime("%Y-%m-%d")
    s_title = s.title()
    try:
        return datetime.strptime(s_title, "%d-%b-%Y").strftime("%Y-%m-%d")
    except ValueError:
        # Handle documented official NSE legacy quirk (e.g. cm13JUL2020bhav.csv uses 2-digit '13-Jul-20')
        return datetime.strptime(s_title, "%d-%b-%y").strftime("%Y-%m-%d")


def normalize_bhavcopy_csv_text(
    csv_text: str,
    *,
    source_file: str,
    source_sha256: str,
) -> NormalizedBhavcopyResult:
    reader = csv.DictReader(io.StringIO(csv_text))
    headers = [h.strip() for h in (reader.fieldnames or []) if h and h.strip()]
    fmt = detect_bhavcopy_format(headers)

    clean_rows: list[CanonicalBhavcopyRow] = []
    quarantined: list[QuarantinedBhavcopyRow] = []
    seen_keys: set[tuple[str, str, str]] = set()
    series_counter: Counter[str] = Counter()
    dup_count = 0
    total_raw = 0

    for idx, raw in enumerate(reader, start=1):
        r = {k.strip(): (v.strip() if isinstance(v, str) else "") for k, v in raw.items() if k and k.strip()}
        if not any(r.values()):
            continue
        total_raw += 1

        if fmt == BhavcopyFormat.LEGACY_13COL:
            sym = r.get("SYMBOL", "")
            ser = r.get("SERIES", "")
            isin = r.get("ISIN", "")
            dt_raw = r.get("TIMESTAMP", "")
            op_s, hi_s, lo_s, cl_s, pc_s = r.get("OPEN", ""), r.get("HIGH", ""), r.get("LOW", ""), r.get("CLOSE", ""), r.get("PREVCLOSE", "")
            last_s, vwap_s = r.get("LAST", ""), ""
            vol_s, val_s, trd_s = r.get("TOTTRDQTY", ""), r.get("TOTTRDVAL", ""), r.get("TOTALTRADES", "")
        else:
            sym = r.get("TckrSymb", "")
            ser = r.get("SctySrs", "")
            isin = r.get("ISIN", "")
            dt_raw = r.get("TradDt", "")
            op_s, hi_s, lo_s, cl_s, pc_s = r.get("OpnPric", ""), r.get("HghPric", ""), r.get("LwPric", ""), r.get("ClsPric", ""), r.get("PrvsClsgPric", "")
            last_s, vwap_s = r.get("LastPric", ""), r.get("VWAP", "")
            vol_s, val_s, trd_s = r.get("TtlTradgVol", ""), r.get("TtlTrfVal", ""), r.get("TtlNbOfTxsExctd", "")

        if not sym or not isin or not ser or not dt_raw:
            quarantined.append(QuarantinedBhavcopyRow(row_number=idx, reason="missing_required_identifier", raw_symbol=sym, raw_isin=isin, raw_series=ser))
            continue

        try:
            trade_date = _parse_trade_date(dt_raw, fmt)
        except ValueError:
            quarantined.append(QuarantinedBhavcopyRow(row_number=idx, reason=f"invalid_trade_date:{dt_raw}", raw_symbol=sym, raw_isin=isin, raw_series=ser))
            continue

        try:
            op, hi, lo, cl, pc = float(op_s), float(hi_s), float(lo_s), float(cl_s), float(pc_s)
            last_price = float(last_s) if last_s not in ("", "-") else None
            vwap = float(vwap_s) if vwap_s not in ("", "-") else None
            vol, val = float(vol_s), float(val_s)
            trades = int(float(trd_s)) if trd_s != "" else None
        except ValueError:
            quarantined.append(QuarantinedBhavcopyRow(row_number=idx, reason="invalid_numeric_field", raw_symbol=sym, raw_isin=isin, raw_series=ser))
            continue

        if min(op, hi, lo, cl) <= 0:
            quarantined.append(QuarantinedBhavcopyRow(row_number=idx, reason="non_positive_price", raw_symbol=sym, raw_isin=isin, raw_series=ser))
            continue
        if hi < max(op, cl, lo) - 1e-6 or lo > min(op, cl, hi) + 1e-6:
            quarantined.append(QuarantinedBhavcopyRow(row_number=idx, reason="invalid_ohlc_relationship", raw_symbol=sym, raw_isin=isin, raw_series=ser))
            continue
        if vol < 0 or val < 0:
            quarantined.append(QuarantinedBhavcopyRow(row_number=idx, reason="negative_volume_or_turnover", raw_symbol=sym, raw_isin=isin, raw_series=ser))
            continue

        key = (isin.upper(), trade_date, ser.upper())
        if key in seen_keys:
            dup_count += 1
            quarantined.append(QuarantinedBhavcopyRow(row_number=idx, reason="duplicate_isin_date_series", raw_symbol=sym, raw_isin=isin, raw_series=ser))
            continue
        seen_keys.add(key)

        series_counter[ser.upper()] += 1
        clean_rows.append(
            CanonicalBhavcopyRow(
                trade_date=trade_date,
                isin=isin.upper(),
                symbol=sym.upper(),
                series=ser.upper(),
                open=op,
                high=hi,
                low=lo,
                close=cl,
                prev_close=pc,
                last_price=last_price,
                vwap=vwap,
                volume=vol,
                turnover=val,
                trades=trades,
                source_format=fmt,
                source_file=source_file,
                source_sha256=source_sha256,
            )
        )

    return NormalizedBhavcopyResult(
        source_file=source_file,
        source_sha256=source_sha256,
        source_format=fmt,
        total_raw_rows=total_raw,
        clean_rows_count=len(clean_rows),
        quarantined_rows_count=len(quarantined),
        duplicate_key_count=dup_count,
        series_counts=dict(sorted(series_counter.items())),
        clean_rows=clean_rows,
        quarantined_rows=quarantined,
    )


def normalize_bhavcopy_zip(zip_path: Path) -> NormalizedBhavcopyResult:
    raw_bytes = zip_path.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        member = zf.namelist()[0]
        csv_text = zf.read(member).decode("utf-8-sig")
    return normalize_bhavcopy_csv_text(csv_text, source_file=zip_path.name, source_sha256=sha)
