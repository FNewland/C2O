"""Wall-clock time in the course's time zone.

The timetable keeps dates and wall-clock times ("Monday 17:30") in ``America/Toronto``, so a
weekly copy across the change to summer time (Sunday 14 March 2027, 02:00 EST -> 03:00 EDT)
keeps 17:30. ``zoneinfo`` does the work where the system has the time-zone database; the
python:3.13-slim image and some function runtimes may not, so for America/Toronto (and the other
North American eastern zones) the current rule is built in: summer time from the second Sunday
of March at 02:00 to the first Sunday of November at 02:00, UTC-4, otherwise UTC-5.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone, tzinfo

DEFAULT_TZ = "America/Toronto"
_EASTERN = {"America/Toronto", "America/Montreal", "America/New_York", "America/Nipigon",
            "America/Thunder_Bay", "America/Iqaluit", "US/Eastern", "Canada/Eastern", "EST5EDT"}


class _Eastern(tzinfo):
    """North American eastern time, rule of 2007 onwards."""

    def __repr__(self) -> str:
        return "Eastern(builtin)"

    @staticmethod
    def _bounds(year: int) -> tuple[datetime, datetime]:
        # second Sunday of March, first Sunday of November, 02:00 local standard / daylight
        mar = date(year, 3, 8)
        mar += timedelta(days=(6 - mar.weekday()) % 7)
        nov = date(year, 11, 1)
        nov += timedelta(days=(6 - nov.weekday()) % 7)
        return datetime.combine(mar, time(2)), datetime.combine(nov, time(1))   # naive local

    def utcoffset(self, dt):
        return timedelta(hours=-4) if self.dst(dt) else timedelta(hours=-5)

    def dst(self, dt):
        if dt is None:
            return timedelta(0)
        start, end = self._bounds(dt.year)
        naive = dt.replace(tzinfo=None)
        # ambiguous hour in November: fold=0 is the first (daylight) occurrence
        if end <= naive < end + timedelta(hours=1):
            return timedelta(hours=1) if not getattr(dt, "fold", 0) else timedelta(0)
        return timedelta(hours=1) if start <= naive < end else timedelta(0)

    def tzname(self, dt):
        return "EDT" if self.dst(dt) else "EST"

    def fromutc(self, dt):
        start, end = self._bounds(dt.year)
        std = dt.replace(tzinfo=None) - timedelta(hours=5)
        # summer time from 07:00 UTC on the March day to 06:00 UTC on the November day
        if start + timedelta(hours=0) <= std < end:
            return (std + timedelta(hours=1)).replace(tzinfo=self)
        return std.replace(tzinfo=self)


_BUILTIN = _Eastern()


def zone(name: str | None = None) -> tzinfo:
    name = name or DEFAULT_TZ
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:  # noqa: BLE001 -- no tz database in this image
        if name in _EASTERN:
            return _BUILTIN
        if name in ("UTC", "Etc/UTC"):
            return timezone.utc
        raise ValueError(f"unknown time zone {name!r} and no time-zone database")


def local(d: str | date, hhmm: str, tz: tzinfo) -> datetime:
    """An aware datetime for a wall-clock time on a date. A time that does not exist (the hour
    skipped in March) moves forward an hour; an ambiguous one takes the first occurrence."""
    if isinstance(d, str):
        d = date.fromisoformat(d)
    h, m = (int(x) for x in hhmm.split(":"))
    naive = datetime(d.year, d.month, d.day, h, m)
    aware = naive.replace(tzinfo=tz)
    # round trip through UTC: a skipped time comes back different
    back = aware.astimezone(timezone.utc).astimezone(tz)
    if back.replace(tzinfo=None) != naive:
        aware = (naive + timedelta(hours=1)).replace(tzinfo=tz)
    return aware


def iso(dt: datetime) -> str:
    """ISO 8601 with offset, seconds precision."""
    return dt.isoformat(timespec="seconds")


def utc_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(value: str) -> datetime:
    """An ISO time; 'Z' accepted; naive times are UTC."""
    v = str(value).strip()
    if v.endswith("Z"):
        v = v[:-1] + "+00:00"
    dt = datetime.fromisoformat(v)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
