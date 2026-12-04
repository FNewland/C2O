"""Unit handling at the boundary (TOOL_MAP principle 5).

Masses are SI kilograms inside (strings such as ``"0.35 kg"`` or ``"185 gram"``
are parsed by ``c2o_core.units``; a bare number is refused because "350" could
be grams or kilograms). Lead times and schedule durations are kept in days
(calendar days ``_d``, working days ``_wd``): the plan is a calendar, and a
procurement plan in seconds helps nobody. Durations in case files are strings
with units (``"12 wk"``, ``"60 d"``); ``wk``/``week`` is added here because
``c2o_core.units`` has no week. Money is a bare number in the currency that the
file declares (``currency: kCAD``); there is no conversion between currencies.
"""
from __future__ import annotations

import re
from datetime import date, datetime

from ._core import units

_WEEK = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?)\s*(wk|wks|week|weeks)\s*$")


class QuantityError(ValueError):
    pass


def mass_kg(raw, where: str = "") -> float:
    if isinstance(raw, bool) or raw is None:
        raise QuantityError(f"{where}: give a mass with a unit, for example \"0.35 kg\"")
    if isinstance(raw, (int, float)):
        raise QuantityError(f"{where}: give a unit (for example \"{raw} kg\" or \"{raw} gram\")")
    try:
        return units.parse(raw, "mass")
    except Exception as e:  # noqa: BLE001 - re-raised with the location
        raise QuantityError(f"{where}: {e}") from e


def days(raw, where: str = "") -> float:
    """Duration in days from ``"12 wk"``, ``"60 d"``, ``"36 h"``; bare numbers refused."""
    if isinstance(raw, bool) or raw is None:
        raise QuantityError(f"{where}: give a duration with a unit, for example \"12 wk\"")
    if isinstance(raw, (int, float)):
        raise QuantityError(f"{where}: give a unit (for example \"{raw} wk\" or \"{raw} d\")")
    m = _WEEK.match(str(raw))
    if m:
        return float(m.group(1)) * 7.0
    if re.search(r"\b(month|months|mo)\s*$", str(raw)):
        raise QuantityError(f"{where}: months have no fixed length; give weeks or days")
    try:
        return units.parse(raw, "time") / 86400.0
    except Exception as e:  # noqa: BLE001
        raise QuantityError(f"{where}: {e}") from e


def as_date(raw, where: str = "") -> date:
    if isinstance(raw, datetime):
        return raw.date()
    if isinstance(raw, date):
        return raw
    try:
        return date.fromisoformat(str(raw)[:10])
    except ValueError as e:
        raise QuantityError(f"{where}: dates are ISO 8601 (YYYY-MM-DD), got {raw!r}") from e
