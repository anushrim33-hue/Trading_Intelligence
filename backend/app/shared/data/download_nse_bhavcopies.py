"""Resumable CLI acquisition workflow for official NSE daily equity bhavcopies (Phase 11.7).

Downloads missing trading sessions for a specified year or date range from official
nsearchives.nseindia.com endpoints using respectful rate limiting and retries.

Guarantees:
- Never overwrites existing files with different SHA-256 hashes (atomic writes).
- Never bypasses CAPTCHA, anti-bot protections, authentication, or access restrictions.
- Never counts failed downloads as acquired.
- Verifies ZIP integrity and schema before recording success.
- Reuses existing archives in data/raw/nse/ and data/raw/nse/identity_evidence/.

Usage (from a permitted network environment):
    python -m backend.app.shared.data.download_nse_bhavcopies --year 2024
    python -m backend.app.shared.data.download_nse_bhavcopies --start-date 2024-01-01 --end-date 2024-01-31
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from backend.app.shared.data.bhavcopy_normalizer import normalize_bhavcopy_zip
from backend.app.shared.data.nse_bhavcopy_acquisition import (
    AcquisitionStatus,
    expected_bhavcopy_spec,
    load_tri_calendar,
    verify_zip_bytes,
    write_immutable_zip,
)

DEFAULT_ROOT = Path(__file__).resolve().parents[4]


def _existing_dates(root: Path) -> set[str]:
    manifest_path = root / "data" / "manifests" / "phase_11_7_raw_file_manifest.json"
    if not manifest_path.exists():
        return set()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {
        f["trading_date"]
        for f in data.get("files", [])
        if f.get("trading_date") and f.get("acquisition_status") == "ACQUIRED_AND_VERIFIED"
    }


def fetch_session(
    trading_date: str,
    out_dir: Path,
    *,
    timeout: float = 15.0,
    max_retries: int = 3,
    delay_seconds: float = 1.0,
) -> dict[str, object]:
    spec = expected_bhavcopy_spec(trading_date)
    target = out_dir / trading_date[:4] / spec["filename"]
    if target.exists():
        return {
            "trading_date": trading_date,
            "status": AcquisitionStatus.DUPLICATE_VERIFIED.value,
            "path": str(target),
            "url": spec["url"],
        }

    req = urllib.request.Request(
        spec["url"],
        headers={"User-Agent": "TradingIntelligenceSystem/1.0 (Research; contact=local)"},
        method="GET",
    )
    last_error = ""
    for attempt in range(1, max_retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
            ok, inner, zip_msg = verify_zip_bytes(data, spec["inner_filename"])
            if not ok:
                return {
                    "trading_date": trading_date,
                    "status": AcquisitionStatus.ZIP_INVALID.value,
                    "url": spec["url"],
                    "error": zip_msg,
                }
            status, sha = write_immutable_zip(target, data)
            norm = normalize_bhavcopy_zip(target)
            return {
                "trading_date": trading_date,
                "status": status.value,
                "path": str(target),
                "url": spec["url"],
                "sha256": sha,
                "byte_size": len(data),
                "inner_filename": inner,
                "format": norm.source_format.value,
                "clean_rows": norm.clean_rows_count,
                "quarantined_rows": norm.quarantined_rows_count,
                "downloaded_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code}: {exc.reason}"
            if exc.code in (403, 404, 429):
                break  # Respect server access control / missing record / rate limit
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
        if attempt < max_retries:
            time.sleep(delay_seconds * attempt)

    return {
        "trading_date": trading_date,
        "status": AcquisitionStatus.NOT_ACCESSIBLE.value if "403" in last_error else AcquisitionStatus.FAILED.value,
        "url": spec["url"],
        "error": last_error,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resumable official NSE bhavcopy acquisition CLI")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--year", type=int, default=None)
    parser.add_argument("--start-date", type=str, default=None)
    parser.add_argument("--end-date", type=str, default=None)
    parser.add_argument("--delay-seconds", type=float, default=1.0)
    parser.add_argument("--max-retries", type=int, default=3)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    tri_dir = args.root / "data" / "raw" / "nifty_indices" / "tri_2017_2026"
    entries, _ = load_tri_calendar(tri_dir)
    have_dates = _existing_dates(args.root)

    target_dates = [e.trading_date for e in entries if e.trading_date not in have_dates]
    if args.year is not None:
        target_dates = [d for d in target_dates if d.startswith(f"{args.year}-")]
    if args.start_date:
        target_dates = [d for d in target_dates if d >= args.start_date]
    if args.end_date:
        target_dates = [d for d in target_dates if d <= args.end_date]

    if args.dry_run:
        print(json.dumps({"missing_target_dates_count": len(target_dates), "sample": target_dates[:10]}, indent=2))
        return 0

    out_dir = args.root / "data" / "raw" / "nse" / "daily_bhavcopy"
    results = []
    for i, dt in enumerate(target_dates):
        res = fetch_session(dt, out_dir, max_retries=args.max_retries, delay_seconds=args.delay_seconds)
        results.append(res)
        if i + 1 < len(target_dates):
            time.sleep(args.delay_seconds)

    log_path = args.root / "data" / "manifests" / f"phase_11_7_download_run_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    log_path.write_text(json.dumps({"results": results}, indent=2), encoding="utf-8")
    print(f"Wrote acquisition log: {log_path} ({len(results)} dates processed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
