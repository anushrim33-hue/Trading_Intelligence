"""Phase 11.8.16 — Exchange-observed audit of all 41 ISIN transition pairs.

Strictly read-only over nse_daily_eq_cache.parquet and existing manifests.
NOTE: Observed bhavcopy price ratios are EXCHANGE_OBSERVED_EVIDENCE_ONLY and NEVER
substitute for an official NSE corporate-action circular.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "warehouse" / "nse_daily_eq_cache.parquet"
UNRES_CSV = ROOT / "docs" / "PHASE_11_8_4B_UNRESOLVED_TRANSITIONS.csv"
OUT_JSON = ROOT / "data" / "manifests" / "phase_11_8_16_isin_transitions_audit.json"


def _classify_observed_ratio(ratio: float | None) -> str:
    if ratio is None:
        return "MISSING_EQ_LEG_OBSERVATION"
    if 0.08 <= ratio <= 0.13:
        return "EXCHANGE_OBSERVED_CANDIDATE_10_FOR_1_SPLIT_CIRCULAR_REQUIRED"
    if 0.17 <= ratio <= 0.23:
        return "EXCHANGE_OBSERVED_CANDIDATE_5_FOR_1_SPLIT_CIRCULAR_REQUIRED"
    if 0.44 <= ratio <= 0.56:
        return "EXCHANGE_OBSERVED_CANDIDATE_2_FOR_1_OR_1_1_BONUS_CIRCULAR_REQUIRED"
    if 0.62 <= ratio <= 0.72:
        return "EXCHANGE_OBSERVED_CANDIDATE_3_FOR_2_OR_1_2_BONUS_CIRCULAR_REQUIRED"
    if 0.90 <= ratio <= 1.10:
        return "EXCHANGE_OBSERVED_PAR_OR_ISIN_RESTRUCTURE_CIRCULAR_REQUIRED"
    return "EXCHANGE_OBSERVED_NON_STANDARD_RATIO_CIRCULAR_REQUIRED"


def main() -> int:
    pp = str(PARQUET).replace("\\", "/").replace("'", "''")
    with UNRES_CSV.open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    con = duckdb.connect(":memory:")
    results = []
    both_legs = 0
    try:
        for r in rows:
            old_i = r["old_isin"].strip().upper()
            new_i = r["new_isin"].strip().upper()
            sym = r["symbol"].strip().upper()
            old_last = con.execute(
                f"SELECT trade_date, close, volume FROM read_parquet('{pp}') "
                f"WHERE isin = ? ORDER BY trade_date DESC LIMIT 1",
                [old_i],
            ).fetchone()
            new_first = con.execute(
                f"SELECT trade_date, open, close, volume FROM read_parquet('{pp}') "
                f"WHERE isin = ? ORDER BY trade_date ASC LIMIT 1",
                [new_i],
            ).fetchone()
            ratio = None
            if old_last and new_first and old_last[1] and float(old_last[1]) > 0:
                ratio = round(float(new_first[1]) / float(old_last[1]), 4)
            if old_last and new_first:
                both_legs += 1

            results.append({
                "transition_id": r["transition_id"],
                "symbol": sym,
                "old_isin": old_i,
                "new_isin": new_i,
                "old_last_date": str(old_last[0]) if old_last else None,
                "old_last_close": round(float(old_last[1]), 2) if old_last else None,
                "new_first_date": str(new_first[0]) if new_first else None,
                "new_first_open": round(float(new_first[1]), 2) if new_first else None,
                "new_first_close": round(float(new_first[2]), 2) if new_first else None,
                "observed_open_to_prev_close_ratio": ratio,
                "suspected_action_hint": _classify_observed_ratio(ratio),
                "acquisition_status": "INSUFFICIENT_EVIDENCE",
                "primary_circular_status": "NOT_FOUND_LOCALLY",
                "investigation_status": "UNRESOLVED_PRIMARY_CIRCULAR_PENDING",
                "evidence_confidence": "EXCHANGE_OBSERVED_ONLY",
                "audited_at_utc": datetime.now(timezone.utc).isoformat(),
            })
    finally:
        con.close()

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Audited {len(results)} pairs | Both EQ legs observed: {both_legs}/{len(results)} -> {OUT_JSON}")
    for x in results[:8]:
        print(
            f"  {x['transition_id']}: {x['old_last_date']} ({x['old_last_close']}) -> "
            f"{x['new_first_date']} ({x['new_first_open']}) ratio={x['observed_open_to_prev_close_ratio']} "
            f"[{x['suspected_action_hint']}]"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
