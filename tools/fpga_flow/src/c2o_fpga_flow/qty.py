"""Quantities this tool needs that ``c2o_core.units`` does not define.

``c2o_core.units`` has no dimension for an event rate (1/time), a particle flux
(1/(area time)) or the FIT unit. The helpers below parse those at the case-file
boundary and return SI floats (per second, per m^2 per second); everything else
goes through ``c2o_core.units``. Rates are always *per second* inside the tool.

Accepted forms (number, space, unit):

* rate: ``"1.25e-9 /day"``, ``"1.5e-4 /s"``, ``"2 /yr"``, ``"3 /h"``, ``"2000 FIT"``
  (failures per 1e9 device hours), ``"1.5e-4 1/s"``
* flux: ``"2 /cm2/s"``, ``"13 /cm2/h"``, ``"1e4 /m2/s"``

A bare number is refused for both: it is ambiguous (per second? per day?).
"""
from __future__ import annotations

import math
import re

from ._core import units

HOUR = 3600.0
DAY = 86400.0
YEAR = 365.25 * DAY          # Julian year, as c2o_core.units and the S6 scripts
FIT = 1e-9 / HOUR            # one failure per 1e9 device hours, in 1/s

_TIME = {"s": 1.0, "ms": 1e-3, "min": 60.0, "h": HOUR, "hr": HOUR, "d": DAY, "day": DAY,
         "days": DAY, "yr": YEAR, "year": YEAR, "years": YEAR}
_AREA = {"m2": 1.0, "m^2": 1.0, "cm2": 1e-4, "cm^2": 1e-4, "mm2": 1e-6, "mm^2": 1e-6}
_NUM = r"([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)"


class QuantityError(ValueError):
    pass


def parse_rate(text, key: str = "rate") -> float:
    """Event rate in 1/s from ``"<x> /day"``, ``"<x> FIT"`` and similar."""
    if isinstance(text, bool) or isinstance(text, (int, float)):
        raise QuantityError(f"{key}: give a unit, for example \"{text} /day\" or \"{text} FIT\"")
    s = str(text).strip()
    m = re.fullmatch(_NUM + r"\s*FIT", s)
    if m:
        return float(m.group(1)) * FIT
    m = re.fullmatch(_NUM + r"\s*(?:1)?\s*/\s*(?:bit\s*/\s*)?([A-Za-z]+)", s)
    if m and m.group(2) in _TIME:
        return float(m.group(1)) / _TIME[m.group(2)]
    raise QuantityError(f"{key}: cannot read {text!r} as a rate (use \"/s\", \"/day\", \"/yr\" or \"FIT\")")


def parse_flux(text, key: str = "flux") -> float:
    """Particle flux in 1/(m^2 s) from ``"<x> /cm2/s"`` and similar."""
    if isinstance(text, bool) or isinstance(text, (int, float)):
        raise QuantityError(f"{key}: give a unit, for example \"{text} /cm2/s\"")
    m = re.fullmatch(_NUM + r"\s*/\s*([A-Za-z0-9^]+)\s*/\s*([A-Za-z]+)", str(text).strip())
    if not m or m.group(2) not in _AREA or m.group(3) not in _TIME:
        raise QuantityError(f"{key}: cannot read {text!r} as a flux (use \"/cm2/s\" or \"/m2/s\")")
    return float(m.group(1)) / _AREA[m.group(2)] / _TIME[m.group(3)]


def parse_q(text, dim: str, key: str) -> float:
    """A c2o_core quantity; a bare number is refused for time, frequency and area."""
    if isinstance(text, bool) or isinstance(text, (int, float)):
        raise QuantityError(f"{key}: give a unit (for example \"{text} {_hint(dim)}\")")
    try:
        return units.parse(text, dim)
    except Exception as exc:  # c2o_core raises its own error types
        raise QuantityError(f"{key}: {exc}") from exc


def _hint(dim: str) -> str:
    return {"time": "s", "frequency": "MHz", "area": "cm2", "data": "bit"}.get(dim, "")


def per_day(rate_s: float) -> float:
    return rate_s * DAY


def per_year(rate_s: float) -> float:
    return rate_s * YEAR


def to_fit(rate_s: float) -> float:
    return rate_s / FIT


def finite(x: float) -> bool:
    return isinstance(x, float) and math.isfinite(x)
