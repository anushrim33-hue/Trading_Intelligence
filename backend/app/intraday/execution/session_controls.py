"""Session eligibility & forced end-of-day closure using Phase 5 NSETradingCalendar."""

from __future__ import annotations

import pandas as pd

from app.intraday.data.calendar import NSETradingCalendar
from app.intraday.data.schemas import EXCHANGE_TIMEZONE
from app.intraday.data.timestamps import to_utc
from app.intraday.risk.config import IntradayRiskConfig


def evaluate_session_controls(
    ts_utc: str | pd.Timestamp,
    *,
    calendar: NSETradingCalendar | None = None,
    config: IntradayRiskConfig | None = None,
) -> tuple[bool, bool, str]:
    """Return `(entries_allowed, force_exit_now, reason)` for timestamp `ts_utc`."""
    cal = calendar or NSETradingCalendar()
    cfg = config or IntradayRiskConfig()
    ist = to_utc(ts_utc).tz_convert(EXCHANGE_TIMEZONE)
    bounds = cal.session_bounds(ist.date())
    if bounds is None:
        return False, True, "NOT_A_TRADING_SESSION"

    open_t, close_t = bounds
    now_mins = ist.hour * 60 + ist.minute
    open_mins = open_t.hour * 60 + open_t.minute
    close_mins = close_t.hour * 60 + close_t.minute

    if now_mins < open_mins or now_mins >= close_mins:
        return False, True, "OUTSIDE_SESSION_HOURS"
    if now_mins < open_mins + cfg.opening_restriction_minutes:
        return False, False, "OPENING_RESTRICTION_WINDOW"
    if now_mins >= close_mins - cfg.force_exit_minutes_before_close:
        return False, True, "FORCE_CLOSE_WINDOW"
    return True, False, "ELIGIBLE"
