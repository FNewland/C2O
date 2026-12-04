"""Procurement sheet: BOM lines with lead time, grade, need date and order-by date.

Dates are either calendar dates (``2028-03-15``) or launch-relative strings
(``"L-300 d"``, ``"L-14 week"``, ``"L-6 month"`` with a month of 30.44 d, the
convention of books/V2 Ch. 5). Internally every date is a day number relative
to launch (negative before launch), so a sheet with no launch date still works.

Order-by = need-by - lead time - schedule margin. A line is *late* when its
order-by date is before the sheet's ``as_of`` date, and *order now* when it
falls within the ``warn`` window after it.

The export classification field is left empty unless the case fills it: it
belongs to volume L1 (TOOL_MAP T19). Scheduling arithmetic has no published
benchmark, so the sheet is an **engineering estimate** (README, VALIDATION.md).
"""
from __future__ import annotations

import datetime as _dt
import re
from dataclasses import dataclass

from ._core import units

DAYS_PER_MONTH = 30.44                      # books/V2 ch05_icd.py convention
DAYS_PER_WEEK = 7.0
_REL = re.compile(r"^\s*L\s*([+-])\s*(\d+(?:\.\d+)?)\s*([A-Za-z]+)\s*$")
_DUR = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([A-Za-z]+)\s*$")


class DateError(ValueError):
    pass


def duration_days(text: str | float | int) -> float:
    """``"16 week"``, ``"3 month"``, ``"45 d"`` -> days. Weeks and months are local:
    c2o_core.units has no week or month (README, 'What c2o_core should gain')."""
    if isinstance(text, (int, float)) and not isinstance(text, bool):
        raise DateError(f"{text!r}: give a unit (d, week, month)")
    m = _DUR.match(str(text))
    if not m:
        raise DateError(f"cannot read duration {text!r}")
    n, unit = float(m.group(1)), m.group(2)
    if unit in ("week", "weeks", "wk"):
        return n * DAYS_PER_WEEK
    if unit in ("month", "months", "mo"):
        return n * DAYS_PER_MONTH
    return units.parse(f"{n} {unit}", "time") / 86400.0


def day_number(text, launch: _dt.date | None) -> float:
    """A date as days relative to launch (negative before launch)."""
    if isinstance(text, _dt.date):
        if launch is None:
            raise DateError(f"{text}: a calendar date needs launch: <date> in the case")
        return float((text - launch).days)
    s = str(text)
    m = _REL.match(s)
    if m:
        sign = -1.0 if m.group(1) == "-" else 1.0
        return sign * duration_days(f"{m.group(2)} {m.group(3)}")
    try:
        d = _dt.date.fromisoformat(s)
    except ValueError:
        raise DateError(f"cannot read date {text!r} (ISO date or 'L-<n> <unit>')") from None
    return day_number(d, launch)


def date_text(day: float, launch: _dt.date | None) -> str:
    rel = f"L{'-' if day < 0 else '+'}{abs(day):.0f} d"
    if launch is None:
        return rel
    return f"{(launch + _dt.timedelta(days=round(day))).isoformat()} ({rel})"


@dataclass
class Line:
    id: str
    name: str
    qty: int
    grade: str
    lead_days: float
    need_day: float
    order_day: float
    float_days: float                      # order-by minus as-of (negative = late)
    status: str                            # late | order now | ok
    unit_mass_kg: float | None = None
    unit_cost: float | None = None
    supplier: str = ""
    export_class: str = ""
    subsystem: str = ""
    note: str = ""

    @property
    def mass_kg(self) -> float | None:
        return None if self.unit_mass_kg is None else self.qty * self.unit_mass_kg

    @property
    def cost(self) -> float | None:
        return None if self.unit_cost is None else self.qty * self.unit_cost


def schedule(need_day: float, lead_days: float, margin_days: float, as_of_day: float,
             warn_days: float) -> tuple[float, float, str]:
    order = need_day - lead_days - margin_days
    fl = order - as_of_day
    status = "late" if fl < 0 else ("order now" if fl <= warn_days else "ok")
    return order, fl, status


def order_day_by_dates(need: _dt.date, lead_days: float, margin_days: float) -> _dt.date:
    """Second route on calendar dates (used by the tests)."""
    return need - _dt.timedelta(days=lead_days + margin_days)
