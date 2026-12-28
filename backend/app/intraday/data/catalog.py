"""Independent metadata catalog for Track B intraday datasets."""

from __future__ import annotations

import json
from pathlib import Path

from app.intraday.data.schemas import IntradayCatalogEntry, IntradayIngestionRecord


class IntradayCatalog:
    """File-backed JSON catalog strictly separate from Track A's positional catalog."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._entries_file = self.base_dir / "intraday_catalog.json"
        self._runs_file = self.base_dir / "intraday_ingestion_runs.json"

    def _read_json(self, path: Path) -> list[dict]:
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def _write_json(self, path: Path, rows: list[dict]) -> None:
        path.write_text(json.dumps(rows, indent=2, default=str), encoding="utf-8")

    def upsert_entry(self, entry: IntradayCatalogEntry) -> None:
        rows = [r for r in self._read_json(self._entries_file) if r.get("dataset_name") != entry.dataset_name]
        rows.append(entry.model_dump(mode="json"))
        self._write_json(self._entries_file, rows)

    def list_entries(self) -> list[IntradayCatalogEntry]:
        return [IntradayCatalogEntry.model_validate(r) for r in self._read_json(self._entries_file)]

    def record_run(self, record: IntradayIngestionRecord) -> None:
        rows = self._read_json(self._runs_file)
        rows.append(record.model_dump(mode="json"))
        self._write_json(self._runs_file, rows)

    def list_runs(self) -> list[IntradayIngestionRecord]:
        return [IntradayIngestionRecord.model_validate(r) for r in self._read_json(self._runs_file)]
