"""Phase 11.9 — Predictive Research Dataset Engine & Leakage Auditor.

Strictly respects Phase 11.8 governance:
- Never modifies immutable raw data or pending human-review decisions.
- Never fabricates intraday data (Track B is honestly marked BLOCKED).
- Adjusted/survivorship-safe Track A ML training dataset is honestly marked BLOCKED.
- Exploratory unadjusted Track A dataset is explicitly tagged RESEARCH_READY_WITH_LIMITATIONS.
"""

from __future__ import annotations

import csv
import time
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from app.research.feature_catalog import (
    FEATURE_SET_VERSION,
    TRACK_A_FEATURE_CATALOG,
    TRACK_A_FEATURE_NAMES,
    TRACK_B_INTRADAY_FEATURE_SPEC,
    compute_daily_features,
)
from app.research.fingerprints import (
    compute_feature_configuration_fingerprint,
    compute_research_dataset_fingerprint,
    compute_source_data_fingerprint,
    compute_target_configuration_fingerprint,
)
from app.research.target_engine import (
    DEFAULT_HORIZON_DAYS,
    DEFAULT_OUTPERF_THRESHOLD,
    TARGET_DEFINITIONS,
    TARGET_VERSION,
    generate_track_a_targets,
)
from app.shared.security_master.eligibility import DatasetEligibilityStatus
from app.shared.security_master.remediation_engine import build_master_remediation_inventory

REPO_ROOT = Path(__file__).resolve().parents[3]
PARQUET_PATH = REPO_ROOT / "data" / "warehouse" / "nse_daily_eq_cache.parquet"
TRI_DIR = REPO_ROOT / "data" / "raw" / "nifty_indices" / "tri_2017_2026"
EXPLORATORY_OUT = REPO_ROOT / "data" / "warehouse" / "research_exploratory_track_a.parquet"

DATASET_SCHEMA_VERSION = "phase11_9_v1"


def get_canonical_fingerprint() -> str:
    """Return the preserved Phase 11.8 immutable source-data fingerprint."""
    return compute_source_data_fingerprint()


def get_all_fingerprints() -> dict[str, str]:
    """Return all distinct canonical SHA-256 fingerprint identities."""
    src_fp = compute_source_data_fingerprint()
    feat_a_fp = compute_feature_configuration_fingerprint(
        feature_set_version=FEATURE_SET_VERSION,
        track="TRACK_A_POSITIONAL",
        feature_specs=TRACK_A_FEATURE_CATALOG,
    )
    tgt_a_fp = compute_target_configuration_fingerprint(
        target_version=TARGET_VERSION,
        track="TRACK_A_POSITIONAL",
        target_specs=[t for t in TARGET_DEFINITIONS if t["track"] == "TRACK_A_POSITIONAL"],
        horizon_days=DEFAULT_HORIZON_DAYS,
        outperf_threshold=DEFAULT_OUTPERF_THRESHOLD,
    )
    feat_b_fp = compute_feature_configuration_fingerprint(
        feature_set_version="track_b_intraday_spec_v1",
        track="TRACK_B_INTRADAY",
        feature_specs=TRACK_B_INTRADAY_FEATURE_SPEC,
    )
    tgt_b_fp = compute_target_configuration_fingerprint(
        target_version="track_b_intraday_spec_v1",
        track="TRACK_B_INTRADAY",
        target_specs=[t for t in TARGET_DEFINITIONS if t["track"] == "TRACK_B_INTRADAY"],
    )
    ds_exp_fp = compute_research_dataset_fingerprint(
        source_data_fingerprint=src_fp,
        track="TRACK_A_POSITIONAL",
        dataset_id="track_a_exploratory_unadjusted_v1",
        dataset_schema_version=DATASET_SCHEMA_VERSION,
        date_coverage="2016-12-30 to 2026-12-23",
        universe_definition="NSE_ALL_EQ_UNADJUSTED",
        eligibility_policy="exploratory_unadjusted_with_limitations_v1",
        feature_configuration_fingerprint=feat_a_fp,
        target_configuration_fingerprint=tgt_a_fp,
        generation_config={"series": "EQ", "price_adjustment": "UNADJUSTED_RAW_BHAVCOPY"},
    )
    ds_ml_fp = compute_research_dataset_fingerprint(
        source_data_fingerprint=src_fp,
        track="TRACK_A_POSITIONAL",
        dataset_id="track_a_ml_adjusted_survivorship_safe_v1",
        dataset_schema_version=DATASET_SCHEMA_VERSION,
        date_coverage="2017-01-02 to 2026-12-23",
        universe_definition="NIFTY500_PIT_HUMAN_APPROVED",
        eligibility_policy="strict_adjusted_survivorship_safe_v1",
        feature_configuration_fingerprint=feat_a_fp,
        target_configuration_fingerprint=tgt_a_fp,
        generation_config={"series": "EQ", "price_adjustment": "VERIFIED_CA_ADJUSTED"},
    )
    ds_b_fp = compute_research_dataset_fingerprint(
        source_data_fingerprint=src_fp,
        track="TRACK_B_INTRADAY",
        dataset_id="track_b_intraday_15m_30m_60m_v1",
        dataset_schema_version=DATASET_SCHEMA_VERSION,
        date_coverage="UNAVAILABLE",
        universe_definition="NSE_INTRADAY_1M_5M",
        eligibility_policy="requires_genuine_intraday_feed_v1",
        feature_configuration_fingerprint=feat_b_fp,
        target_configuration_fingerprint=tgt_b_fp,
        generation_config={"horizons": ["15m", "30m", "60m"]},
    )
    return {
        "source_data_fingerprint": src_fp,
        "feature_configuration_fingerprint": feat_a_fp,
        "target_configuration_fingerprint": tgt_a_fp,
        "research_dataset_exploratory_fingerprint": ds_exp_fp,
        "research_dataset_ml_fingerprint": ds_ml_fp,
        "research_dataset_intraday_fingerprint": ds_b_fp,
    }


@lru_cache(maxsize=1)
def load_benchmark_tri_df() -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    if not TRI_DIR.exists():
        return pd.DataFrame(columns=["trade_date", "bench_close"])
    for p in sorted(TRI_DIR.glob("*.csv")):
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                d_raw = (r.get("Date") or "").strip()
                v_raw = (r.get("Total Returns Index") or "").strip()
                if not d_raw or not v_raw:
                    continue
                try:
                    dt = datetime.strptime(d_raw, "%d %b %Y").strftime("%Y-%m-%d")
                    val = float(v_raw)
                except ValueError:
                    continue
                rows.append({"trade_date": dt, "bench_close": val})
    if not rows:
        return pd.DataFrame(columns=["trade_date", "bench_close"])
    df = pd.DataFrame(rows).drop_duplicates(subset=["trade_date"], keep="last")
    return df.sort_values("trade_date").reset_index(drop=True)


def get_trading_dates() -> list[str]:
    tri = load_benchmark_tri_df()
    if not tri.empty:
        return tri["trade_date"].astype(str).tolist()
    return []


def run_leakage_checks(
    df: pd.DataFrame,
    feature_cols: list[str],
    target_cols: list[str],
) -> dict[str, Any]:
    """Automated point-in-time & target-leakage checks on a generated research frame."""
    dup_count = int(df.duplicated(subset=["symbol", "trade_date"]).sum()) if {"symbol", "trade_date"}.issubset(df.columns) else 0
    overlap = sorted(set(feature_cols).intersection(set(target_cols)))
    invalid_target_window = 0
    if {"target_complete", "trade_date", "target_end_date"}.issubset(df.columns):
        comp = df[df["target_complete"] == True]  # noqa: E712
        invalid_target_window = int((comp["target_end_date"].astype(str) <= comp["trade_date"].astype(str)).sum())

    checks = {
        "no_target_cols_in_features": len(overlap) == 0,
        "no_duplicate_symbol_date": dup_count == 0,
        "valid_forward_target_windows": invalid_target_window == 0,
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "duplicate_symbol_date_count": dup_count,
        "target_feature_overlap": overlap,
        "invalid_target_window_count": invalid_target_window,
    }


def build_exploratory_track_a_dataset(
    *,
    symbols: list[str] | None = None,
    max_symbols: int = 25,
    write_parquet: bool = False,
) -> dict[str, Any]:
    """Build a reproducible exploratory unadjusted Track A feature+target dataset."""
    t0 = time.perf_counter()
    if not PARQUET_PATH.exists():
        raise FileNotFoundError(f"Market cache missing: {PARQUET_PATH}")

    pp = str(PARQUET_PATH).replace("\\", "/").replace("'", "''")
    con = duckdb.connect(":memory:")
    try:
        if symbols:
            clean_syms = [s.strip().upper() for s in symbols if s.strip()]
        else:
            top = con.execute(
                f"""
                SELECT symbol, SUM(turnover) AS tot
                FROM read_parquet('{pp}')
                WHERE trade_date >= '2026-01-01'
                GROUP BY symbol
                ORDER BY tot DESC
                LIMIT {int(max_symbols)}
                """
            ).fetchall()
            clean_syms = [str(r[0]) for r in top]

        placeholders = ", ".join(["?"] * len(clean_syms))
        raw_df = con.execute(
            f"""
            SELECT trade_date, symbol, isin, series, open, high, low, close, volume
            FROM read_parquet('{pp}')
            WHERE symbol IN ({placeholders})
            ORDER BY symbol ASC, trade_date ASC
            """,
            clean_syms,
        ).fetchdf()
    finally:
        con.close()

    # Deduplicate same (symbol, trade_date) deterministically before feature calc
    input_rows = len(raw_df)
    raw_df = raw_df.drop_duplicates(subset=["symbol", "trade_date"], keep="last")
    bench = load_benchmark_tri_df()
    fps = get_all_fingerprints()
    src_fp = fps["source_data_fingerprint"]
    feat_fp = fps["feature_configuration_fingerprint"]
    tgt_fp = fps["target_configuration_fingerprint"]
    ds_fp = compute_research_dataset_fingerprint(
        source_data_fingerprint=src_fp,
        track="TRACK_A_POSITIONAL",
        dataset_id="track_a_exploratory_unadjusted_v1",
        dataset_schema_version=DATASET_SCHEMA_VERSION,
        date_coverage="2016-12-30 to 2026-12-23",
        universe_definition=f"SUBSET:{','.join(sorted(clean_syms))}" if symbols else f"TOP_TURNOVER_{max_symbols}",
        eligibility_policy="exploratory_unadjusted_with_limitations_v1",
        feature_configuration_fingerprint=feat_fp,
        target_configuration_fingerprint=tgt_fp,
        generation_config={"series": "EQ", "price_adjustment": "UNADJUSTED_RAW_BHAVCOPY", "symbols_count": len(clean_syms)},
    )

    frames: list[pd.DataFrame] = []
    for _, grp in raw_df.groupby("symbol", sort=True):
        feat_df = compute_daily_features(grp, bench)
        full_df = generate_track_a_targets(feat_df, bench, horizon_days=DEFAULT_HORIZON_DAYS)
        full_df["source_dataset"] = "nse_daily_eq_cache.parquet"
        full_df["eligibility_status"] = DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS.value
        full_df["source_data_fingerprint"] = src_fp
        full_df["dataset_fingerprint"] = ds_fp
        frames.append(full_df)

    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    incomplete_horizon = int((~combined["target_complete"]).sum()) if not combined.empty else 0
    insufficient_lookback = (
        int(combined["ret_20d"].isna().sum()) if (not combined.empty and "ret_20d" in combined.columns) else 0
    )
    eligible_rows = (
        int((combined["target_complete"] & combined["ret_20d"].notna()).sum())
        if not combined.empty
        else 0
    )

    leakage = run_leakage_checks(
        combined,
        TRACK_A_FEATURE_NAMES,
        ["fwd_ret_20d", "bench_fwd_ret_20d", "rel_ret_20d", "outperf_label_20d"],
    )

    written_path = None
    if write_parquet and not combined.empty:
        EXPLORATORY_OUT.parent.mkdir(parents=True, exist_ok=True)
        combined.to_parquet(EXPLORATORY_OUT, index=False)
        written_path = str(EXPLORATORY_OUT.relative_to(REPO_ROOT)).replace("\\", "/")

    runtime_s = round(time.perf_counter() - t0, 3)
    return {
        "dataset_id": "track_a_exploratory_unadjusted_v1",
        "track": "TRACK_A_POSITIONAL",
        "eligibility_status": DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS.value,
        "source_data_fingerprint": src_fp,
        "research_dataset_fingerprint": ds_fp,
        "feature_configuration_fingerprint": feat_fp,
        "target_configuration_fingerprint": tgt_fp,
        "dataset_fingerprint": ds_fp,
        "feature_set_version": FEATURE_SET_VERSION,
        "target_version": TARGET_VERSION,
        "symbols_count": len(clean_syms),
        "input_rows": input_rows,
        "output_rows": int(len(combined)),
        "eligible_supervised_rows": eligible_rows,
        "exclusion_summary": {
            "total_candidate_observations": input_rows,
            "eligible_observations": eligible_rows,
            "excluded_observations": max(0, len(combined) - eligible_rows),
            "insufficient_20d_lookback": insufficient_lookback,
            "incomplete_20d_target_horizon": incomplete_horizon,
            "deduplicated_rows": input_rows - len(raw_df),
        },
        "leakage_checks": leakage,
        "runtime_seconds": runtime_s,
        "written_parquet": written_path,
    }


def get_research_datasets_inventory() -> list[dict[str, Any]]:
    inv = build_master_remediation_inventory()
    a = inv["domain_a_membership_review"]
    b = inv["domain_b_isin_transitions"]
    c = inv["domain_c_corporate_action_coverage"]
    fps = get_all_fingerprints()
    src_fp = fps["source_data_fingerprint"]
    feat_fp = fps["feature_configuration_fingerprint"]
    tgt_fp = fps["target_configuration_fingerprint"]
    tri = load_benchmark_tri_df()
    parquet_exists = PARQUET_PATH.exists()

    return [
        {
            "dataset_id": "track_a_exploratory_unadjusted_v1",
            "name": "Track A Daily Exploratory (Unadjusted EOD)",
            "track": "TRACK_A_POSITIONAL",
            "date_coverage": "2016-12-30 to 2026-12-23",
            "sessions": int(len(tri)) if not tri.empty else 2474,
            "observations": 4373387 if parquet_exists else 0,
            "securities": 3758 if parquet_exists else 0,
            "feature_count": len(TRACK_A_FEATURE_CATALOG),
            "target_definition": "20D forward return vs Nifty 500 TRI (unadjusted exploratory only)",
            "eligibility_status": DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS.value,
            "source_data_fingerprint": src_fp,
            "research_dataset_fingerprint": fps["research_dataset_exploratory_fingerprint"],
            "feature_configuration_fingerprint": feat_fp,
            "target_configuration_fingerprint": tgt_fp,
            "dataset_fingerprint": fps["research_dataset_exploratory_fingerprint"],
            "generation_status": "READY_ON_DEMAND",
            "limitations": [
                "Unadjusted raw NSE bhavcopy prices (not corporate-action adjusted).",
                f"{a['pending_human_review']} membership events remain PENDING_HUMAN_REVIEW.",
                f"{b['unresolved_pairs']} ISIN transition pairs quarantined pending primary circulars.",
            ],
        },
        {
            "dataset_id": "track_a_ml_adjusted_survivorship_safe_v1",
            "name": "Track A Adjusted & Survivorship-Safe ML Dataset",
            "track": "TRACK_A_POSITIONAL",
            "date_coverage": "2017-01-02 to 2026-12-23",
            "sessions": int(len(tri)) if not tri.empty else 2474,
            "observations": 0,
            "securities": 0,
            "feature_count": len(TRACK_A_FEATURE_CATALOG),
            "target_definition": "20D adjusted forward return relative to Nifty 500 TRI",
            "eligibility_status": DatasetEligibilityStatus.BLOCKED.value,
            "source_data_fingerprint": src_fp,
            "research_dataset_fingerprint": fps["research_dataset_ml_fingerprint"],
            "feature_configuration_fingerprint": feat_fp,
            "target_configuration_fingerprint": tgt_fp,
            "dataset_fingerprint": fps["research_dataset_ml_fingerprint"],
            "generation_status": "BLOCKED",
            "limitations": [
                f"{a['pending_human_review']} membership events pending human approval.",
                f"{b['unresolved_pairs']} unresolved ISIN transition pairs lack primary circulars.",
                f"{c['not_yet_investigated']} / {c['total_observed_isins']} ISINs not yet investigated for corporate actions.",
            ],
        },
        {
            "dataset_id": "track_b_intraday_15m_30m_60m_v1",
            "name": "Track B Intraday Research Dataset (15m/30m/60m)",
            "track": "TRACK_B_INTRADAY",
            "date_coverage": "N/A",
            "sessions": 0,
            "observations": 0,
            "securities": 0,
            "feature_count": len(TRACK_B_INTRADAY_FEATURE_SPEC),
            "target_definition": "15m / 30m / 60m forward intraday returns",
            "eligibility_status": DatasetEligibilityStatus.BLOCKED.value,
            "source_data_fingerprint": src_fp,
            "research_dataset_fingerprint": fps["research_dataset_intraday_fingerprint"],
            "feature_configuration_fingerprint": None,
            "target_configuration_fingerprint": None,
            "dataset_fingerprint": fps["research_dataset_intraday_fingerprint"],
            "generation_status": "BLOCKED",
            "limitations": [
                "No genuine historical 1-minute or 5-minute market data exists in repository.",
                "Synthetic interpolation from daily OHLCV is strictly prohibited.",
            ],
        },
    ]


def get_research_readiness_summary() -> dict[str, Any]:
    inv = build_master_remediation_inventory()
    a = inv["domain_a_membership_review"]
    b = inv["domain_b_isin_transitions"]
    c = inv["domain_c_corporate_action_coverage"]
    tri = load_benchmark_tri_df()
    fp = get_canonical_fingerprint()

    blockers = [
        {
            "id": "BLK_MEMBERSHIP_REVIEW",
            "domain": "Track A Universe",
            "severity": "CRITICAL",
            "count": a["pending_human_review"],
            "description": f"{a['pending_human_review']} / {a['total_events']} historical Nifty 500 membership events remain PENDING_HUMAN_REVIEW.",
            "status": "OPEN",
        },
        {
            "id": "BLK_ISIN_TRANSITIONS",
            "domain": "Corporate Actions",
            "severity": "CRITICAL",
            "count": b["unresolved_pairs"],
            "description": f"{b['unresolved_pairs']} observed ISIN transition pairs lack primary official circulars.",
            "status": "OPEN",
        },
        {
            "id": "BLK_CA_COVERAGE",
            "domain": "Corporate Actions",
            "severity": "HIGH",
            "count": c["not_yet_investigated"],
            "description": f"{c['not_yet_investigated']} / {c['total_observed_isins']} observed ISINs are NOT_YET_INVESTIGATED for corporate actions.",
            "status": "OPEN",
        },
        {
            "id": "BLK_INTRADAY_DATA",
            "domain": "Track B Intraday",
            "severity": "BLOCKER",
            "count": 0,
            "description": "No genuine historical 1-minute or 5-minute intraday market data exists locally.",
            "status": "BLOCKED",
        },
    ]

    fps = get_all_fingerprints()
    return {
        "overall_status": DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS.value,
        "track_a_exploratory_status": DatasetEligibilityStatus.RESEARCH_READY_WITH_LIMITATIONS.value,
        "track_a_ml_training_status": DatasetEligibilityStatus.BLOCKED.value,
        "track_b_intraday_status": DatasetEligibilityStatus.BLOCKED.value,
        "source_data_fingerprint": fps["source_data_fingerprint"],
        "research_dataset_fingerprint": fps["research_dataset_exploratory_fingerprint"],
        "feature_configuration_fingerprint": fps["feature_configuration_fingerprint"],
        "target_configuration_fingerprint": fps["target_configuration_fingerprint"],
        "dataset_fingerprint": fps["source_data_fingerprint"],
        "historical_sessions": 2474,
        "benchmark_tri_sessions": int(len(tri)),
        "feature_count_track_a": len(TRACK_A_FEATURE_CATALOG),
        "target_count_track_a": sum(1 for t in TARGET_DEFINITIONS if t["track"] == "TRACK_A_POSITIONAL"),
        "target_count_track_b": sum(1 for t in TARGET_DEFINITIONS if t["track"] == "TRACK_B_INTRADAY"),
        "blockers": blockers,
    }
