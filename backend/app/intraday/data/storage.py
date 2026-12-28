"""Independent intraday Parquet storage (partitioned by instrument/interval/date) & DuckDB."""

from __future__ import annotations

import os
import re
from pathlib import Path

import duckdb
import pandas as pd

from app.intraday.data.schemas import IntradayInterval

_SAFE_VIEW_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class IntradayStorageManager:
    """Stores Track B intraday Parquet data strictly separate from Track A daily data."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = Path(base_dir) / "intraday_bars"
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _partition_file(
        self,
        instrument_id: str,
        interval: IntradayInterval,
        trading_date: str,
    ) -> Path:
        safe_inst = re.sub(r"[^A-Za-z0-9_-]", "_", instrument_id)
        folder = (
            self.base_dir
            / f"interval={interval.value}"
            / f"instrument={safe_inst}"
            / f"date={trading_date}"
        )
        folder.mkdir(parents=True, exist_ok=True)
        return folder / "bars.parquet"

    def write_partitioned_detailed(
        self,
        df: pd.DataFrame,
        *,
        instrument_id: str,
        interval: IntradayInterval,
        incremental: bool = False,
    ) -> tuple[list[Path], int, int, int, int]:
        """Atomically write intraday bars partitioned by interval, instrument, and trading_date.

        Returns:
            `(written_paths, total_rows_in_touched_partitions, rows_inserted, rows_updated, dups_skipped)`
        """
        written_paths: list[Path] = []
        total_rows = 0
        rows_inserted = 0
        rows_updated = 0
        dups_skipped = 0

        for trading_date, grp in df.groupby("trading_date", sort=True):
            path = self._partition_file(instrument_id, interval, str(trading_date))
            out_df = grp.copy()
            if incremental and path.exists():
                existing = pd.read_parquet(path)
                existing_count = len(existing)
                combined = pd.concat([existing, out_df], ignore_index=True)
                before = len(combined)
                combined = combined.drop_duplicates(subset=["symbol", "bar_start"], keep="first")
                dups_skipped += before - len(combined)
                rows_inserted += max(0, len(combined) - existing_count)
                out_df = combined
            else:
                if path.exists():
                    rows_updated += int(len(out_df))
                else:
                    rows_inserted += int(len(out_df))

            out_df = out_df.sort_values("bar_start", kind="mergesort").reset_index(drop=True)
            tmp_path = path.with_suffix(".parquet.tmp")
            out_df.to_parquet(tmp_path, index=False, engine="pyarrow")
            os.replace(tmp_path, path)
            written_paths.append(path)
            total_rows += int(len(out_df))

        return written_paths, total_rows, rows_inserted, rows_updated, dups_skipped

    def write_partitioned(
        self,
        df: pd.DataFrame,
        *,
        instrument_id: str,
        interval: IntradayInterval,
        incremental: bool = False,
    ) -> tuple[list[Path], int, int]:
        """Write intraday bars partitioned by interval, instrument, and trading_date."""
        paths, total_rows, _, _, dups_skipped = self.write_partitioned_detailed(
            df,
            instrument_id=instrument_id,
            interval=interval,
            incremental=incremental,
        )
        return paths, total_rows, dups_skipped

    def read_all(self, interval: IntradayInterval) -> pd.DataFrame:
        glob_root = self.base_dir / f"interval={interval.value}"
        files = sorted(glob_root.rglob("bars.parquet"))
        if not files:
            return pd.DataFrame()
        return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)

    def query_duckdb(
        self,
        interval: IntradayInterval,
        sql: str | None = None,
        *,
        view_name: str = "intraday_bars",
    ) -> pd.DataFrame:
        if not _SAFE_VIEW_RE.match(view_name):
            raise ValueError(f"Invalid DuckDB view identifier: '{view_name}'")
        pattern = str(self.base_dir / f"interval={interval.value}" / "**" / "bars.parquet").replace("\\", "/")
        escaped = pattern.replace("'", "''")
        with duckdb.connect(database=":memory:") as conn:
            conn.execute(
                f"CREATE OR REPLACE VIEW {view_name} AS SELECT * FROM read_parquet('{escaped}', hive_partitioning=false)"
            )
            return conn.execute(sql or f"SELECT * FROM {view_name}").df()
