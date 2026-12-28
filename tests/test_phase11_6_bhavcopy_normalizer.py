"""Tests for Phase 11.6 dual-format NSE bhavcopy normalizer & validator."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.shared.data.bhavcopy_normalizer import (
    BhavcopyFormat,
    detect_bhavcopy_format,
    normalize_bhavcopy_csv_text,
    normalize_bhavcopy_zip,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_real_legacy_and_udiff_archives_normalize_cleanly():
    legacy_zip = REPO_ROOT / "data/raw/nse/identity_evidence/2024/cm27MAR2024bhav.csv.zip"
    udiff_zip = REPO_ROOT / "data/raw/nse/identity_evidence/2024/BhavCopy_NSE_CM_0_0_0_20240927_F_0000.csv.zip"

    leg = normalize_bhavcopy_zip(legacy_zip)
    assert leg.source_format == BhavcopyFormat.LEGACY_13COL
    assert leg.clean_rows_count == 2729
    assert leg.quarantined_rows_count == 0
    assert leg.duplicate_key_count == 0
    assert "EQ" in leg.series_counts and "BE" in leg.series_counts

    udf = normalize_bhavcopy_zip(udiff_zip)
    assert udf.source_format == BhavcopyFormat.CM_UDIFF_34COL
    assert udf.clean_rows_count == 2899
    assert udf.quarantined_rows_count == 0
    assert udf.duplicate_key_count == 0
    assert "EQ" in udf.series_counts and "BE" in udf.series_counts


def test_quarantine_invalid_ohlc_duplicates_and_negative_values():
    synthetic_csv = (
        "SYMBOL,SERIES,OPEN,HIGH,LOW,CLOSE,LAST,PREVCLOSE,TOTTRDQTY,TOTTRDVAL,TIMESTAMP,TOTALTRADES,ISIN,\n"
        "GOOD1,EQ,100,110,95,105,105,100,1000,105000,27-MAR-2024,50,INE000A01001,\n"
        "GOOD1,EQ,100,110,95,105,105,100,1000,105000,27-MAR-2024,50,INE000A01001,\n"
        "BADOHLC,BE,100,90,95,105,105,100,1000,105000,27-MAR-2024,50,INE000B01002,\n"
        "NEGVOL,EQ,100,110,95,105,105,100,-5,105000,27-MAR-2024,50,INE000C01003,\n"
        "ZERO,EQ,0,10,0,5,5,5,100,500,27-MAR-2024,10,INE000D01004,\n"
    )
    res = normalize_bhavcopy_csv_text(synthetic_csv, source_file="SYNTHETIC.csv", source_sha256="0" * 64)
    assert res.clean_rows_count == 1
    assert res.duplicate_key_count == 1
    assert res.quarantined_rows_count == 4
    reasons = {q.reason for q in res.quarantined_rows}
    assert reasons == {
        "duplicate_isin_date_series",
        "invalid_ohlc_relationship",
        "negative_volume_or_turnover",
        "non_positive_price",
    }


def test_unknown_schema_fails_closed():
    with pytest.raises(ValueError, match="Unrecognized NSE bhavcopy schema"):
        detect_bhavcopy_format(["FOO", "BAR", "BAZ"])
