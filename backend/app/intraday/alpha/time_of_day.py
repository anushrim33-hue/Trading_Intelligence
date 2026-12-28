"""Category 6: Intraday Time-of-Day & Session Patterns (I43–I46, 10%)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.intraday.alpha.base import build_intraday_frame, make_intraday_na
from app.intraday.alpha.schemas import IntradayCalcStatus, IntradayFactorResult
from app.intraday.data.schemas import EXCHANGE_TIMEZONE
from app.intraday.data.timestamps import to_utc


def compute_intraday_tod_factors(
    as_of: str | pd.Timestamp,
    symbols: list[str],
) -> dict[str, IntradayFactorResult]:
    """Compute session-time position factors (I45, I46); I43/I44 require multi-day history."""
    syms = sorted({s.strip().upper() for s in symbols})
    ist = to_utc(as_of).tz_convert(EXCHANGE_TIMEZONE)
    minutes_from_open = (ist.hour * 60 + ist.minute) - (9 * 60 + 15)
    frac = float(np.clip(minutes_from_open / 375.0, 0.0, 1.0))
    # Opening (first 60m) = 1.0, Midday = 0.0, Closing (last 60m) = 0.5
    if minutes_from_open < 60:
        phase = 1.0
    elif minutes_from_open >= 315:
        phase = 0.5
    else:
        phase = 0.0

    return {
        "I43": make_intraday_na("I43", "Requires multi-day same-minute historical volume profile.", symbols=syms, as_of=str(as_of)),
        "I44": make_intraday_na("I44", "Requires multi-day same-minute historical range profile.", symbols=syms, as_of=str(as_of)),
        "I45": IntradayFactorResult(
            factor_id="I45",
            status=IntradayCalcStatus.COMPUTED,
            data=build_intraday_frame([{"symbol": s, "value": frac} for s in syms], as_of),
        ),
        "I46": IntradayFactorResult(
            factor_id="I46",
            status=IntradayCalcStatus.COMPUTED,
            data=build_intraday_frame([{"symbol": s, "value": phase} for s in syms], as_of),
        ),
    }
