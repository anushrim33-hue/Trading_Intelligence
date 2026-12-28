"""Indian equity exchange trading calendar (sessions, holidays, special sessions)."""

from __future__ import annotations

from datetime import date, time

import pandas as pd

from app.intraday.data.schemas import EXCHANGE_TIMEZONE, IntradayInterval

DEFAULT_SESSION_OPEN = time(9, 15)
DEFAULT_SESSION_CLOSE = time(15, 30)


class NSETradingCalendar:
    """Configurable NSE cash-equity intraday session calendar."""

    def __init__(
        self,
        *,
        holidays: set[date] | None = None,
        special_sessions: dict[date, tuple[time, time]] | None = None,
        session_open: time = DEFAULT_SESSION_OPEN,
        session_close: time = DEFAULT_SESSION_CLOSE,
    ) -> None:
        self.holidays: set[date] = set(holidays or set())
        self.special_sessions: dict[date, tuple[time, time]] = dict(special_sessions or {})
        self.session_open = session_open
        self.session_close = session_close

    def is_trading_day(self, day: date) -> bool:
        if day in self.special_sessions:
            return True
        if day in self.holidays:
            return False
        return day.weekday() < 5

    def session_bounds(self, day: date) -> tuple[time, time] | None:
        if not self.is_trading_day(day):
            return None
        return self.special_sessions.get(day, (self.session_open, self.session_close))

    def is_valid_bar_timestamp(
        self,
        ts_utc: pd.Timestamp,
        interval: IntradayInterval,
    ) -> bool:
        """Check whether a UTC bar timestamp falls inside session hours and aligns to interval."""
        if pd.isna(ts_utc):
            return False
        ist = ts_utc.tz_convert(EXCHANGE_TIMEZONE)
        bounds = self.session_bounds(ist.date())
        if bounds is None:
            return False
        open_t, close_t = bounds
        t = ist.time()
        # A bar starting at or after session close crosses the session boundary.
        if t < open_t or t >= close_t:
            return False
        if ist.second != 0 or ist.microsecond != 0:
            return False
        return (ist.minute % interval.minutes) == 0

    def expected_bar_starts(self, day: date, interval: IntradayInterval) -> list[pd.Timestamp]:
        """Generate expected UTC `bar_start` timestamps for one trading session."""
        bounds = self.session_bounds(day)
        if bounds is None:
            return []
        open_t, close_t = bounds
        start_ist = pd.Timestamp(
            year=day.year, month=day.month, day=day.day,
            hour=open_t.hour, minute=open_t.minute, tz=EXCHANGE_TIMEZONE,
        )
        end_ist = pd.Timestamp(
            year=day.year, month=day.month, day=day.day,
            hour=close_t.hour, minute=close_t.minute, tz=EXCHANGE_TIMEZONE,
        )
        # Regular 1m/5m bars start in [open_t, close_t)
        grid = pd.date_range(
            start=start_ist,
            end=end_ist - pd.Timedelta(minutes=interval.minutes),
            freq=f"{interval.minutes}min",
        )
        return [ts.tz_convert("UTC") for ts in grid]
