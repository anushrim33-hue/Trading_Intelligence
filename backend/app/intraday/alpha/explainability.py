"""Explainability builder for Track B intraday alpha scores."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.registry import DEFAULT_INTRADAY_REGISTRY, IntradayFactorRegistry
from app.intraday.alpha.schemas import IntradayAlphaExplanation, IntradayGateResult


def build_intraday_explanation(
    *,
    symbol: str,
    as_of: str,
    score_row: dict,
    normalized_factors: dict[str, pd.DataFrame],
    gates: list[IntradayGateResult],
    top_n: int = 3,
    registry: IntradayFactorRegistry = DEFAULT_INTRADAY_REGISTRY,
) -> IntradayAlphaExplanation:
    sym = symbol.strip().upper()
    contribs: list[dict] = []
    for spec in registry.all():
        df = normalized_factors.get(spec.factor_id)
        if df is None or df.empty:
            continue
        m = df.loc[df["symbol"].astype(str).str.upper() == sym, "normalized_z"]
        if not m.empty and pd.notna(m.iloc[0]) and np.isfinite(m.iloc[0]):
            z = float(m.iloc[0])
            contribs.append(
                {
                    "factor_id": spec.factor_id,
                    "name": spec.name,
                    "normalized_z": round(z, 6),
                    "contribution": round(spec.weight * z, 6),
                }
            )

    pos = sorted([c for c in contribs if c["contribution"] > 0], key=lambda x: x["contribution"], reverse=True)[:top_n]
    neg = sorted([c for c in contribs if c["contribution"] < 0], key=lambda x: x["contribution"])[:top_n]
    cat_scores = {k.replace("cat_", ""): v for k, v in score_row.items() if k.startswith("cat_")}

    notes: list[str] = []
    if score_row.get("missing_factors"):
        notes.append(f"{len(score_row['missing_factors'])} factor(s) unavailable or missing; no silent weight redistribution applied.")
    if not all(g.passed for g in gates):
        notes.append("One or more risk/data gates failed.")

    return IntradayAlphaExplanation(
        symbol=sym,
        as_of=as_of,
        composite_alpha=score_row.get("composite_alpha"),
        coverage_pct=float(score_row.get("coverage_pct", 0.0)),
        status=str(score_row.get("status", "BLOCKED_LOW_COVERAGE")),
        category_scores=cat_scores,
        strongest_positive=pos,
        strongest_negative=neg,
        missing_factors=list(score_row.get("missing_factors", [])),
        gates=gates,
        confidence_notes=notes,
    )
