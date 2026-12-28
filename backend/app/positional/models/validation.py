"""Chronological walk-forward validation with purging, embargo, and holdout reservation.

Guarantees:
- No random train/test splitting.
- Purges any training observation whose 20-day target window (`exit_date`) overlaps
  the validation period (`val_start`).
- Applies an explicit `embargo_days` gap after `val_start` / before train cutoff.
- Optionally reserves the latest `holdout_days` (default 504 trading days ~ 2 years)
  untouched as a final holdout when sufficient history exists.
- Fold-specific preprocessing (`FoldPreprocessor`) fits ONLY on training fold data.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.models.schemas import WalkForwardFold


class FoldPreprocessor:
    """Fits median imputation and feature clipping strictly inside a single training fold."""

    def __init__(self, *, clip_std: float = 4.0) -> None:
        self.clip_std = clip_std
        self._medians: pd.Series | None = None
        self._means: pd.Series | None = None
        self._stds: pd.Series | None = None
        self._columns: list[str] = []

    def fit(self, X_train: pd.DataFrame) -> FoldPreprocessor:
        self._columns = list(X_train.columns)
        numeric = X_train.apply(pd.to_numeric, errors="coerce")
        self._medians = numeric.median(axis=0).fillna(0.0)
        imputed = numeric.fillna(self._medians)
        self._means = imputed.mean(axis=0)
        stds = imputed.std(axis=0, ddof=0).replace(0.0, 1.0)
        self._stds = stds.fillna(1.0)
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if self._medians is None or self._means is None or self._stds is None:
            raise RuntimeError("FoldPreprocessor must be fit on training fold before transform().")
        numeric = X[self._columns].apply(pd.to_numeric, errors="coerce")
        imputed = numeric.fillna(self._medians)
        scaled = (imputed - self._means) / self._stds
        return scaled.clip(lower=-self.clip_std, upper=self.clip_std)

    def fit_transform(self, X_train: pd.DataFrame) -> pd.DataFrame:
        return self.fit(X_train).transform(X_train)


def split_final_holdout(
    df: pd.DataFrame,
    *,
    date_col: str = "signal_date",
    holdout_trading_days: int = 504,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Reserve the latest `holdout_trading_days` (~2 years) untouched if history permits."""
    work = df.copy()
    work[date_col] = pd.to_datetime(work[date_col], utc=True, errors="coerce")
    unique_dates = sorted(work[date_col].dropna().unique())
    if len(unique_dates) <= holdout_trading_days:
        return work, work.iloc[0:0].copy()

    cutoff = unique_dates[-holdout_trading_days]
    dev_df = work.loc[work[date_col] < cutoff].copy().reset_index(drop=True)
    holdout_df = work.loc[work[date_col] >= cutoff].copy().reset_index(drop=True)
    return dev_df, holdout_df


def generate_purged_walk_forward_folds(
    df: pd.DataFrame,
    *,
    date_col: str = "signal_date",
    label_end_col: str = "exit_date",
    min_train_dates: int = 60,
    val_window_dates: int = 20,
    step_dates: int = 20,
    embargo_dates: int = 5,
    expanding: bool = True,
    max_train_dates: int | None = None,
) -> list[tuple[pd.Index, pd.Index, WalkForwardFold]]:
    """Generate chronological purged + embargoed walk-forward folds.

    Every training sample satisfies:
    1. `signal_date < train_cutoff` (where `train_cutoff` is at least `embargo_dates`
       trading dates before `val_start`).
    2. `exit_date < val_start` (purging any overlapping 20-day target window).
    """
    work = df.copy()
    sig_dt = pd.to_datetime(work[date_col], utc=True, errors="coerce")
    end_dt = (
        pd.to_datetime(work[label_end_col], utc=True, errors="coerce")
        if label_end_col in work.columns
        else sig_dt
    )
    unique_dates = sorted(sig_dt.dropna().unique())

    folds: list[tuple[pd.Index, pd.Index, WalkForwardFold]] = []
    fold_id = 0
    cursor = min_train_dates + embargo_dates

    while cursor + val_window_dates <= len(unique_dates):
        val_start = unique_dates[cursor]
        val_end = unique_dates[cursor + val_window_dates - 1]
        train_end_idx = cursor - embargo_dates - 1
        train_end = unique_dates[train_end_idx]

        if expanding or max_train_dates is None:
            train_start = unique_dates[0]
        else:
            start_idx = max(0, train_end_idx - max_train_dates + 1)
            train_start = unique_dates[start_idx]

        # Purging: exclude any training observation whose label exit_date >= val_start
        train_mask = (
            sig_dt.notna()
            & (sig_dt >= train_start)
            & (sig_dt <= train_end)
            & end_dt.notna()
            & (end_dt < val_start)
        )
        val_mask = sig_dt.notna() & (sig_dt >= val_start) & (sig_dt <= val_end)

        train_idx = work.index[train_mask]
        val_idx = work.index[val_mask]
        if len(train_idx) > 0 and len(val_idx) > 0:
            meta = WalkForwardFold(
                fold_id=fold_id,
                train_start=pd.Timestamp(train_start).isoformat(),
                train_end=pd.Timestamp(train_end).isoformat(),
                val_start=pd.Timestamp(val_start).isoformat(),
                val_end=pd.Timestamp(val_end).isoformat(),
                purge_days=int((sig_dt.notna() & (sig_dt <= train_end) & (end_dt >= val_start)).sum()),
                embargo_days=embargo_dates,
                n_train=int(len(train_idx)),
                n_val=int(len(val_idx)),
            )
            folds.append((train_idx, val_idx, meta))
            fold_id += 1

        cursor += step_dates

    return folds
