"""Purged & embargoed cross-validation and strict final-holdout protection."""

from __future__ import annotations

import pandas as pd

from app.governance.schemas import DataIntegrityGateResult, TrackIdentity


def enforce_untouched_holdout(
    dev_end: str | pd.Timestamp,
    holdout_start: str | pd.Timestamp,
) -> None:
    """Fail closed if development/validation data overlaps the untouched final holdout."""
    de = pd.Timestamp(dev_end)
    hs = pd.Timestamp(holdout_start)
    de = de.tz_localize("UTC") if de.tzinfo is None else de.tz_convert("UTC")
    hs = hs.tz_localize("UTC") if hs.tzinfo is None else hs.tz_convert("UTC")
    if de >= hs:
        raise ValueError(
            f"Final holdout contamination detected: dev_end ({de.isoformat()}) >= holdout_start ({hs.isoformat()})."
        )


def generate_purged_cv_splits(
    df: pd.DataFrame,
    *,
    signal_col: str = "signal_date",
    label_end_col: str = "exit_date",
    n_splits: int = 5,
    embargo_rows: int = 5,
) -> list[tuple[pd.Index, pd.Index]]:
    """Generate purged + embargoed chronological K-fold CV splits."""
    if n_splits < 2:
        raise ValueError("n_splits must be >= 2.")
    work = df.copy()
    sig = pd.to_datetime(work[signal_col], utc=True, errors="coerce")
    end = pd.to_datetime(work[label_end_col], utc=True, errors="coerce")
    unique_dates = sorted(sig.dropna().unique())
    if len(unique_dates) < n_splits * 2:
        raise ValueError("Insufficient unique dates for purged K-fold CV.")

    chunk = len(unique_dates) // n_splits
    splits: list[tuple[pd.Index, pd.Index]] = []
    for k in range(n_splits):
        val_start_i = k * chunk
        val_end_i = (k + 1) * chunk if k < n_splits - 1 else len(unique_dates)
        val_dates = unique_dates[val_start_i:val_end_i]
        val_start = val_dates[0]
        val_end = val_dates[-1]

        embargo_cutoff_i = min(len(unique_dates) - 1, val_end_i + embargo_rows - 1)
        embargo_end = unique_dates[embargo_cutoff_i]

        val_mask = (sig >= val_start) & (sig <= val_end)
        # Purge training rows whose label window overlaps validation, and embargo after val_end
        train_before = (sig < val_start) & (end < val_start)
        train_after = sig > embargo_end
        train_mask = train_before | train_after

        splits.append((work.index[train_mask], work.index[val_mask]))
    return splits


def evaluate_data_integrity_gate(
    *,
    track: TrackIdentity,
    pit_ok: bool,
    survivorship_ok: bool,
    corporate_actions_ok: bool,
    timestamps_ok: bool,
    no_duplicates_ok: bool,
    benchmark_ok: bool,
    labels_ok: bool,
) -> DataIntegrityGateResult:
    """Block validation when any mandatory data-integrity gate fails."""
    checks = {
        "pit_availability": pit_ok,
        "survivorship_free": survivorship_ok,
        "corporate_actions": corporate_actions_ok,
        "timestamp_alignment": timestamps_ok,
        "no_duplicates": no_duplicates_ok,
        "benchmark_completeness": benchmark_ok,
        "label_correctness": labels_ok,
    }
    reasons = [f"FAILED:{name}" for name, ok in checks.items() if not ok]
    return DataIntegrityGateResult(track=track, passed=len(reasons) == 0, checks=checks, rejection_reasons=reasons)
