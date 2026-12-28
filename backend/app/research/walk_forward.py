"""Phase 11.9 — Hardened Chronological Walk-Forward Validation & Purge Engine.

Strictly forbids random splitting and enforces exchange-trading-calendar target-window
separation across train, validation, and test partitions.

Mathematical invariant for horizon H trading days:
  If validation starts on exchange trading date V = calendar[val_start_idx],
  a training observation at calendar[t] has target_end = calendar[t + H].
  Zero overlap requires: t + H < val_start_idx  <=>  purge_days >= H.

Fails closed when purge_days < horizon_days (marks fold INVALID_INSUFFICIENT_PURGE).
"""

from __future__ import annotations

from typing import Any, Literal

import pandas as pd
from pydantic import BaseModel, Field

from app.research.fingerprints import compute_validation_configuration_fingerprint


class WalkForwardFold(BaseModel):
    fold_id: str
    mode: Literal["expanding", "rolling"]
    train_start: str
    train_end: str
    train_days: int
    train_target_end_max: str
    purge_days: int
    purge_train_val_start: str | None = None
    purge_train_val_end: str | None = None
    purged_sessions_train_val: int = 0
    val_start: str
    val_end: str
    val_days: int
    val_target_end_max: str
    purge_val_test_start: str | None = None
    purge_val_test_end: str | None = None
    purged_sessions_val_test: int = 0
    test_start: str
    test_end: str
    test_days: int
    boundary_check_train_val_passed: bool = True
    boundary_check_val_test_passed: bool = True
    boundary_check_passed: bool = True
    fold_status: str = "FOLD_VALIDATED"
    failure_reason: str | None = None
    source_data_fingerprint: str = ""
    validation_configuration_fingerprint: str = ""
    dataset_fingerprint: str = ""
    eligibility_status: str = "RESEARCH_READY_WITH_LIMITATIONS"


class WalkForwardPlan(BaseModel):
    mode: Literal["expanding", "rolling"]
    split_policy: str = "CHRONOLOGICAL_ONLY_NO_RANDOM_SPLIT"
    calendar_id: str = "NSE_TRADING_CALENDAR_TRI_2017_2026"
    horizon_days: int = 20
    purge_days: int = 20
    total_sessions: int
    fold_count: int
    all_boundaries_verified: bool = True
    source_data_fingerprint: str = ""
    validation_configuration_fingerprint: str = ""
    folds: list[WalkForwardFold] = Field(default_factory=list)


def generate_walk_forward_folds(
    trading_dates: list[str],
    *,
    mode: Literal["expanding", "rolling"] = "expanding",
    horizon_days: int = 20,
    train_days: int = 756,
    val_days: int = 126,
    test_days: int = 126,
    purge_days: int = 20,
    step_days: int = 126,
    dataset_fingerprint: str = "",
    eligibility_status: str = "RESEARCH_READY_WITH_LIMITATIONS",
) -> WalkForwardPlan:
    """Build deterministic, calendar-aligned chronological walk-forward folds."""
    dates = sorted(set(str(d) for d in trading_dates))
    if horizon_days < 1:
        raise ValueError("horizon_days must be >= 1.")
    if train_days < 20 or val_days < 5 or test_days < 5:
        raise ValueError("Window sizes must satisfy train>=20, val>=5, test>=5.")
    if purge_days < 0:
        raise ValueError("purge_days cannot be negative.")
    if step_days < 1:
        raise ValueError("step_days must be >= 1.")

    val_fp = compute_validation_configuration_fingerprint(
        source_data_fingerprint=dataset_fingerprint,
        mode=mode,
        horizon_days=horizon_days,
        train_days=train_days,
        val_days=val_days,
        test_days=test_days,
        purge_days=purge_days,
        step_days=step_days,
    )

    folds: list[WalkForwardFold] = []
    train_end_idx = train_days - 1
    fold_num = 1

    while True:
        train_start_idx = 0 if mode == "expanding" else max(0, train_end_idx - train_days + 1)
        val_start_idx = train_end_idx + 1 + purge_days
        val_end_idx = val_start_idx + val_days - 1
        test_start_idx = val_end_idx + 1 + purge_days
        test_end_idx = test_start_idx + test_days - 1
        if test_end_idx >= len(dates):
            break

        # Exact exchange-calendar target-end bounds (no calendar-day approximation)
        train_target_end_idx = min(len(dates) - 1, train_end_idx + horizon_days)
        val_target_end_idx = min(len(dates) - 1, val_end_idx + horizon_days)

        tv_ok = (train_end_idx + horizon_days) < val_start_idx
        vt_ok = (val_end_idx + horizon_days) < test_start_idx
        both_ok = tv_ok and vt_ok

        purge_tv_start = dates[train_end_idx + 1] if purge_days > 0 else None
        purge_tv_end = dates[val_start_idx - 1] if purge_days > 0 else None
        purge_vt_start = dates[val_end_idx + 1] if purge_days > 0 else None
        purge_vt_end = dates[test_start_idx - 1] if purge_days > 0 else None

        reason = None
        if not both_ok:
            reason = (
                f"INVALID_INSUFFICIENT_PURGE: purge_days ({purge_days}) < horizon_days ({horizon_days}); "
                "forward target windows overlap protected validation/test partitions."
            )

        folds.append(
            WalkForwardFold(
                fold_id=f"WF_{mode.upper()}_{fold_num:02d}",
                mode=mode,
                train_start=dates[train_start_idx],
                train_end=dates[train_end_idx],
                train_days=train_end_idx - train_start_idx + 1,
                train_target_end_max=dates[train_target_end_idx],
                purge_days=purge_days,
                purge_train_val_start=purge_tv_start,
                purge_train_val_end=purge_tv_end,
                purged_sessions_train_val=purge_days,
                val_start=dates[val_start_idx],
                val_end=dates[val_end_idx],
                val_days=val_end_idx - val_start_idx + 1,
                val_target_end_max=dates[val_target_end_idx],
                purge_val_test_start=purge_vt_start,
                purge_val_test_end=purge_vt_end,
                purged_sessions_val_test=purge_days,
                test_start=dates[test_start_idx],
                test_end=dates[test_end_idx],
                test_days=test_end_idx - test_start_idx + 1,
                boundary_check_train_val_passed=tv_ok,
                boundary_check_val_test_passed=vt_ok,
                boundary_check_passed=both_ok,
                fold_status="FOLD_VALIDATED" if both_ok else "INVALID_INSUFFICIENT_PURGE",
                failure_reason=reason,
                source_data_fingerprint=dataset_fingerprint,
                validation_configuration_fingerprint=val_fp,
                dataset_fingerprint=dataset_fingerprint,
                eligibility_status=eligibility_status if both_ok else "BLOCKED",
            )
        )
        fold_num += 1
        train_end_idx += step_days

    return WalkForwardPlan(
        mode=mode,
        horizon_days=horizon_days,
        purge_days=purge_days,
        total_sessions=len(dates),
        fold_count=len(folds),
        all_boundaries_verified=bool(folds) and all(f.boundary_check_passed for f in folds),
        source_data_fingerprint=dataset_fingerprint,
        validation_configuration_fingerprint=val_fp,
        folds=folds,
    )


def filter_and_purge_fold_observations(
    observations: pd.DataFrame,
    fold: WalkForwardFold,
    *,
    obs_date_col: str = "trade_date",
    target_end_col: str = "target_end_date",
) -> dict[str, Any]:
    """Apply strict multi-security target-window purging for a single fold.

    A training row is retained ONLY if:
      train_start <= obs_date <= train_end AND target_end_date < val_start
    A validation row is retained ONLY if:
      val_start <= obs_date <= val_end AND target_end_date < test_start
    """
    obs = observations[obs_date_col].astype(str)
    tend = observations[target_end_col].astype(str)
    has_target_end = observations[target_end_col].notna()

    train_candidates = (obs >= fold.train_start) & (obs <= fold.train_end)
    train_valid = train_candidates & has_target_end & (tend < fold.val_start)
    purged_train_overlap = int((train_candidates & has_target_end & (tend >= fold.val_start)).sum())

    val_candidates = (obs >= fold.val_start) & (obs <= fold.val_end)
    val_valid = val_candidates & has_target_end & (tend < fold.test_start)
    purged_val_overlap = int((val_candidates & has_target_end & (tend >= fold.test_start)).sum())

    test_valid = (obs >= fold.test_start) & (obs <= fold.test_end) & has_target_end

    train_df = observations[train_valid].copy()
    val_df = observations[val_valid].copy()
    test_df = observations[test_valid].copy()

    max_train_end = str(train_df[target_end_col].max()) if not train_df.empty else None
    max_val_end = str(val_df[target_end_col].max()) if not val_df.empty else None

    return {
        "fold_id": fold.fold_id,
        "train_rows": len(train_df),
        "val_rows": len(val_df),
        "test_rows": len(test_df),
        "purged_train_target_windows": purged_train_overlap,
        "purged_val_target_windows": purged_val_overlap,
        "max_train_target_end": max_train_end,
        "first_protected_val_date": fold.val_start,
        "max_val_target_end": max_val_end,
        "first_protected_test_date": fold.test_start,
        "train_val_leak_free": (max_train_end is None) or (max_train_end < fold.val_start),
        "val_test_leak_free": (max_val_end is None) or (max_val_end < fold.test_start),
    }
