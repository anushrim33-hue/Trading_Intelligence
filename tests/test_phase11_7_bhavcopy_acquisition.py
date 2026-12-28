"""Phase 11.7 tests for reproducible NSE daily bhavcopy acquisition, calendar, coverage & alignment."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

from backend.app.shared.data.bhavcopy_normalizer import (
    BhavcopyFormat,
    normalize_bhavcopy_csv_text,
)
from backend.app.shared.data.nse_bhavcopy_acquisition import (
    AcquisitionStatus,
    align_with_tri,
    build_isin_coverage,
    expected_bhavcopy_spec,
    inspect_and_normalize_archive_zip,
    load_tri_calendar,
    verify_zip_bytes,
    write_immutable_zip,
)

ROOT = Path(__file__).resolve().parents[1]


def _make_zip(member_name: str, text: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(member_name, text)
    return buf.getvalue()


def test_expected_spec_handles_schema_transition():
    legacy = expected_bhavcopy_spec("2024-03-27")
    assert legacy["format"] == BhavcopyFormat.LEGACY_13COL.value
    assert legacy["filename"] == "cm27MAR2024bhav.csv.zip"
    assert "/EQUITIES/2024/MAR/" in legacy["url"]

    udiff = expected_bhavcopy_spec("2024-09-27")
    assert udiff["format"] == BhavcopyFormat.CM_UDIFF_34COL.value
    assert udiff["filename"] == "BhavCopy_NSE_CM_0_0_0_20240927_F_0000.csv.zip"
    assert "/content/cm/" in udiff["url"]


def test_immutable_write_duplicate_and_conflict(tmp_path: Path):
    target = tmp_path / "sample.csv.zip"
    z1 = _make_zip("a.csv", "col\n1\n")
    z2 = _make_zip("a.csv", "col\n2\n")

    s1, h1 = write_immutable_zip(target, z1)
    assert s1 == AcquisitionStatus.ACQUIRED_AND_VERIFIED

    s2, h2 = write_immutable_zip(target, z1)
    assert s2 == AcquisitionStatus.DUPLICATE_VERIFIED
    assert h2 == h1

    s3, h3 = write_immutable_zip(target, z2)
    assert s3 == AcquisitionStatus.CONFLICT_HASH_MISMATCH
    assert h3 == h1
    assert target.read_bytes() == z1


def test_zip_integrity_validation():
    good = _make_zip("cm27MAR2024bhav.csv", "A,B\n1,2\n")
    ok, inner, msg = verify_zip_bytes(good, "cm27MAR2024bhav.csv")
    assert ok is True
    assert inner == "cm27MAR2024bhav.csv"
    assert msg == "PASS"

    bad_ok, _, bad_msg = verify_zip_bytes(b"not a zip file")
    assert bad_ok is False
    assert bad_msg == "BAD_ZIP_FILE"


def test_tri_calendar_alignment_and_isin_coverage():
    tri_dir = ROOT / "data" / "raw" / "nifty_indices" / "tri_2017_2026"
    entries, tri_vals = load_tri_calendar(tri_dir)
    assert len(entries) == 2474
    assert entries[0].trading_date == "2017-01-02"
    assert entries[-1].trading_date == "2026-12-24"

    z_path = ROOT / "data" / "raw" / "nse" / "identity_evidence" / "2024" / "cm27MAR2024bhav.csv.zip"
    rec, norm = inspect_and_normalize_archive_zip(z_path, ROOT, "identity_evidence")
    assert rec.acquisition_status == AcquisitionStatus.ACQUIRED_AND_VERIFIED
    assert rec.schema_format == BhavcopyFormat.LEGACY_13COL.value
    assert norm is not None and norm.clean_rows_count > 0

    cov = build_isin_coverage([norm], ["2024-03-27"])
    assert len(cov) > 0
    assert cov[0]["first_observed_date"] == "2024-03-27"

    aln = align_with_tri({"2024-03-27"}, tri_vals)
    assert aln["matched_dates_count"] == 1
    assert aln["missing_nse_dates_count"] == 2473


def test_symbol_transition_detected_in_coverage():
    hdr = "SYMBOL,SERIES,OPEN,HIGH,LOW,CLOSE,LAST,PREVCLOSE,TOTTRDQTY,TOTTRDVAL,TIMESTAMP,TOTALTRADES,ISIN"
    r1 = normalize_bhavcopy_csv_text(
        f"{hdr}\nOLDTICK,EQ,100,110,95,105,104,100,1000,105000,27-MAR-2024,50,INE000A01011\n",
        source_file="f1.zip",
        source_sha256="abc",
    )
    r2 = normalize_bhavcopy_csv_text(
        f"{hdr}\nNEWTICK,EQ,105,112,102,110,109,105,1200,132000,28-MAR-2024,60,INE000A01011\n",
        source_file="f2.zip",
        source_sha256="def",
    )
    cov = build_isin_coverage([r1, r2], ["2024-03-27", "2024-03-28"])
    assert len(cov) == 1
    assert cov[0]["has_symbol_transition"] is True
    assert cov[0]["symbols"] == "NEWTICK;OLDTICK"
    assert cov[0]["observed_sessions"] == 2
    assert cov[0]["missing_sessions_within_acquired"] == 0
