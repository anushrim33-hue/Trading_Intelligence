"""Cross-sectional robust normalization engine (Track A positional only).

Approved formula:
    z = clip((x - median) / (1.4826 * MAD), -3, 3)

Guarantees:
- Uses only the single historical cross-section for `observation_date`.
- Never normalizes across positional and intraday datasets together.
- Handles zero MAD safely (returns NaN, records group in metadata).
- Preserves NaN values and tracks missingness separately.
- Supports sector-relative normalization and direction reversal for lower-is-better factors.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.positional.factors.schemas import (
    FactorDefinition,
    FactorDirection,
    NormalizationMetadata,
)
from app.shared.data.pit import ensure_utc_timestamp

MAD_CONSISTENCY_CONSTANT = 1.4826
CLIP_LOW = -3.0
CLIP_HIGH = 3.0


def _robust_z_series(values: pd.Series) -> tuple[pd.Series, bool]:
    """Compute clipped robust z-score for a single cross-sectional series.

    Returns:
        `(z_series, is_zero_mad)`
    """
    numeric = pd.to_numeric(values, errors="coerce").astype("float64")
    valid = numeric.dropna()
    if valid.empty:
        return pd.Series(np.nan, index=values.index, dtype="float64"), False

    median = float(valid.median())
    mad = float((valid - median).abs().median())
    scale = MAD_CONSISTENCY_CONSTANT * mad

    if scale == 0.0 or not np.isfinite(scale):
        return pd.Series(np.nan, index=values.index, dtype="float64"), True

    z = ((numeric - median) / scale).clip(lower=CLIP_LOW, upper=CLIP_HIGH)
    return z, False


def normalize_factor_cross_section(
    factor_df: pd.DataFrame,
    factor_def: FactorDefinition,
    observation_date: str | pd.Timestamp,
    *,
    sector_map: dict[str, str] | None = None,
    use_sector_relative: bool | None = None,
    min_sector_size: int = 3,
) -> tuple[pd.DataFrame, NormalizationMetadata]:
    """Normalize a single positional factor cross-section for one observation date."""
    obs_utc = ensure_utc_timestamp(observation_date)
    if factor_df.empty:
        meta = NormalizationMetadata(
            factor_id=factor_def.factor_id,
            observation_date=obs_utc.isoformat(),
            universe_size=0,
            non_null_count=0,
            missing_count=0,
            missing_pct=100.0,
            sector_relative=False,
            direction_reversed=factor_def.direction == FactorDirection.LOWER_IS_BETTER,
        )
        return pd.DataFrame(columns=["symbol", "observation_date", "raw_value", "normalized_z"]), meta

    required = {"symbol", "value"}
    missing = required - set(factor_df.columns)
    if missing:
        raise ValueError(f"Factor DataFrame missing required columns: {sorted(missing)}")

    work = factor_df.copy()
    work["symbol"] = work["symbol"].astype(str).str.strip().str.upper()

    # Strictly enforce single cross-section date if observation_date column exists
    if "observation_date" in work.columns:
        dt_col = pd.to_datetime(work["observation_date"], utc=True, errors="coerce")
        if dt_col.notna().any():
            work = work.loc[dt_col == obs_utc].copy()

    work = work.sort_values("symbol", kind="mergesort").reset_index(drop=True)
    raw_vals = pd.to_numeric(work["value"], errors="coerce").astype("float64")

    sector_rel = (
        factor_def.sector_relative
        if use_sector_relative is None
        else use_sector_relative
    )
    apply_sector = sector_rel and bool(sector_map)

    zero_mad_groups: list[str] = []
    z_out = pd.Series(np.nan, index=work.index, dtype="float64")

    if apply_sector and sector_map is not None:
        normalized_sectors = {k.strip().upper(): v.strip().upper() for k, v in sector_map.items()}
        work["_sector"] = work["symbol"].map(normalized_sectors).fillna("UNKNOWN")
        for sector_name, grp in work.groupby("_sector", sort=True):
            if sector_name != "UNKNOWN" and int(raw_vals.loc[grp.index].notna().sum()) >= min_sector_size:
                gz, is_zero = _robust_z_series(raw_vals.loc[grp.index])
                if is_zero:
                    zero_mad_groups.append(sector_name)
                z_out.loc[grp.index] = gz
            else:
                # Fall back to universe cross-section for undersized/unknown sectors
                gz, is_zero = _robust_z_series(raw_vals)
                if is_zero and "UNIVERSE" not in zero_mad_groups:
                    zero_mad_groups.append("UNIVERSE")
                z_out.loc[grp.index] = gz.loc[grp.index]
    else:
        z_out, is_zero = _robust_z_series(raw_vals)
        if is_zero:
            zero_mad_groups.append("UNIVERSE")

    reversed_flag = factor_def.direction == FactorDirection.LOWER_IS_BETTER
    if reversed_flag:
        z_out = -z_out

    result = pd.DataFrame(
        {
            "symbol": work["symbol"],
            "observation_date": obs_utc,
            "raw_value": raw_vals,
            "normalized_z": z_out,
        }
    )

    universe_size = int(len(result))
    non_null = int(result["raw_value"].notna().sum())
    missing_count = universe_size - non_null
    missing_pct = round((missing_count / universe_size) * 100.0, 4) if universe_size > 0 else 100.0

    meta = NormalizationMetadata(
        factor_id=factor_def.factor_id,
        observation_date=obs_utc.isoformat(),
        universe_size=universe_size,
        non_null_count=non_null,
        missing_count=missing_count,
        missing_pct=missing_pct,
        sector_relative=apply_sector,
        direction_reversed=reversed_flag,
        zero_mad_groups=zero_mad_groups,
    )
    return result, meta
