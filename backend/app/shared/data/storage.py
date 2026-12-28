"""Parquet historical storage manager and DuckDB analytical query engine.

Enforces strict physical and logical separation between Track A (positional)
and Track B (intraday) dataset partitions.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from app.shared.data.schemas import DatasetPartition, MarketTrack, PARTITION_SPECS

_SQL_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _validate_sql_identifier(name: str) -> str:
    """Validate that a DuckDB view name is a safe, plain SQL identifier."""
    if not _SQL_IDENTIFIER_RE.match(name):
        raise ValueError(
            f"Invalid DuckDB view identifier '{name}'. "
            "Must match ^[A-Za-z_][A-Za-z0-9_]*$."
        )
    return name


class ParquetStorageManager:
    """Manages partitioned Parquet read/write under `processed_data_dir`."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._assert_track_separation()

    def _assert_track_separation(self) -> None:
        pos_paths = {
            spec.relative_path
            for spec in PARTITION_SPECS.values()
            if spec.track == MarketTrack.POSITIONAL
        }
        intra_paths = {
            spec.relative_path
            for spec in PARTITION_SPECS.values()
            if spec.track == MarketTrack.INTRADAY
        }
        overlap = pos_paths & intra_paths
        if overlap:
            raise RuntimeError(
                f"Positional and intraday partitions must not overlap: {overlap}"
            )

    def get_partition_dir(self, partition: DatasetPartition) -> Path:
        spec = PARTITION_SPECS[partition]
        path = self.base_dir / spec.relative_path
        path.mkdir(parents=True, exist_ok=True)
        return path

    def get_dataset_file(self, partition: DatasetPartition, filename: str = "data.parquet") -> Path:
        return self.get_partition_dir(partition) / filename

    def write(
        self,
        df: pd.DataFrame,
        partition: DatasetPartition,
        *,
        filename: str = "data.parquet",
        incremental: bool = False,
    ) -> tuple[Path, int, int]:
        """Write DataFrame to a Parquet partition.

        Returns:
            `(path, rows_written, duplicates_skipped)`
        """
        spec = PARTITION_SPECS[partition]
        target_path = self.get_dataset_file(partition, filename=filename)

        duplicates_skipped = 0
        out_df = df.copy()

        if incremental and target_path.exists():
            existing_df = pd.read_parquet(target_path)
            combined = pd.concat([existing_df, out_df], ignore_index=True)
            keys = [k for k in spec.key_columns if k in combined.columns]
            if keys:
                before = len(combined)
                combined = combined.drop_duplicates(subset=keys, keep="first")
                duplicates_skipped = before - len(combined)
            out_df = combined

        out_df.to_parquet(target_path, index=False, engine="pyarrow")
        return target_path, int(len(out_df)), int(duplicates_skipped)

    def read(
        self,
        partition: DatasetPartition,
        *,
        filename: str = "data.parquet",
        columns: list[str] | None = None,
    ) -> pd.DataFrame:
        """Read a Parquet partition back into a pandas DataFrame (preserving NaN)."""
        target_path = self.get_dataset_file(partition, filename=filename)
        if not target_path.exists():
            raise FileNotFoundError(
                f"Parquet file not found for partition '{partition.value}': {target_path}"
            )
        return pd.read_parquet(target_path, columns=columns, engine="pyarrow")

    def exists(self, partition: DatasetPartition, filename: str = "data.parquet") -> bool:
        return self.get_dataset_file(partition, filename=filename).exists()


class DuckDBQueryEngine:
    """Analytical SQL query interface over partitioned Parquet datasets via DuckDB."""

    def __init__(
        self,
        storage: ParquetStorageManager,
        db_path: Path | str = ":memory:",
    ) -> None:
        self.storage = storage
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = duckdb.connect(database=self.db_path)

    def register_partition_view(
        self,
        partition: DatasetPartition,
        *,
        view_name: str | None = None,
        filename: str = "data.parquet",
    ) -> str:
        """Register a DuckDB SQL view directly over a partition's Parquet file."""
        parquet_path = self.storage.get_dataset_file(partition, filename=filename)
        if not parquet_path.exists():
            raise FileNotFoundError(
                f"Cannot register DuckDB view; missing Parquet file: {parquet_path}"
            )
        raw_view = partition.value if view_name is None else view_name
        resolved_view = _validate_sql_identifier(raw_view)
        escaped_path = str(parquet_path).replace("\\", "/").replace("'", "''")
        self._conn.execute(
            f"CREATE OR REPLACE VIEW {resolved_view} AS SELECT * FROM read_parquet('{escaped_path}')"
        )
        return resolved_view

    def query_df(self, sql: str, params: list[Any] | None = None) -> pd.DataFrame:
        """Execute a read-only analytical query and return a DataFrame."""
        if params:
            return self._conn.execute(sql, params).df()
        return self._conn.execute(sql).df()

    def query_partition(
        self,
        partition: DatasetPartition,
        sql: str | None = None,
        *,
        filename: str = "data.parquet",
    ) -> pd.DataFrame:
        """Register `partition` as a view and execute `sql` (or `SELECT *`)."""
        view = self.register_partition_view(partition, filename=filename)
        query = sql or f"SELECT * FROM {view}"
        return self.query_df(query)

    def query_positional(self, sql: str | None = None) -> pd.DataFrame:
        """Query strictly Track A positional daily data."""
        return self.query_partition(DatasetPartition.POSITIONAL_DAILY, sql=sql)

    def query_intraday(
        self,
        interval: str = "1m",
        sql: str | None = None,
    ) -> pd.DataFrame:
        """Query strictly Track B intraday data (`1m` or `5m`)."""
        partition = (
            DatasetPartition.INTRADAY_1M
            if interval == "1m"
            else DatasetPartition.INTRADAY_5M
        )
        return self.query_partition(partition, sql=sql)

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> DuckDBQueryEngine:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
