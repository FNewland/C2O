"""Quantities at the boundary, with the two board units ``c2o_core.units`` does not know.

Everything inside the tool is SI (m, K, W, A, V, ohm). Case files give strings with units,
parsed by :func:`c2o_core.units.parse`, plus two units that only make sense on a board:

* ``mil``: one thousandth of an inch, 25.4 um exactly.
* ``oz``: copper weight in ounces per square foot, read as a *thickness*. The tool uses the
  fabrication convention 1 oz = 1.378 mil = 35.0 um, the constant printed with the IPC-2221
  trace-width formula by Advanced Circuits (see ``data/sources.yaml``: ``ipc2221-advanced``).
  The thickness a mass of 1 oz/ft^2 would have at the IACS density of 8.89 g/cm^3 (NBS
  Handbook 100) is 34.3 um; :data:`OZ_MASS_THICKNESS_M` keeps that value for the record.

Bare numbers are refused for lengths and temperatures (TOOL_MAP principle 5): "1.6" could be
mm or inches, "60" could be degC or K.
"""
from __future__ import annotations

import re

from ._core import units

MIL = 25.4e-6                       # m, exact
OZ_THICKNESS_M = 1.378 * MIL        # 35.0012 um, fabrication convention used with IPC-2221
OZ_MASS_THICKNESS_M = 28.349523125e-3 / 0.09290304 / 8890.0   # 34.33 um (1 oz/ft^2 at 8.89 g/cm^3)

_NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
_RE = re.compile(rf"^\s*({_NUM})\s*(.*?)\s*$")


class QtyError(ValueError):
    pass


def _split(text) -> tuple[float, str]:
    m = _RE.match(str(text))
    if not m:
        raise QtyError(f"cannot parse quantity {text!r}")
    return float(m.group(1)), m.group(2)


def length(text, key: str = "") -> float:
    """Length in m from ``"1.6 mm"``, ``"10 mil"``, ``"35 um"`` or ``"1 oz"`` (copper)."""
    if isinstance(text, bool) or isinstance(text, (int, float)):
        raise QtyError(f"{key or 'length'}: give a unit (for example \"{text} mm\")")
    v, u = _split(text)
    if u in ("mil", "mils", "thou"):
        return v * MIL
    if u in ("oz", "oz/ft2", "oz/ft^2"):
        return v * OZ_THICKNESS_M
    return units.parse(text, "length")


def oz(thickness_m: float) -> float:
    """Copper weight in oz for a thickness (fabrication convention)."""
    return thickness_m / OZ_THICKNESS_M


def to_mil(x_m: float) -> float:
    return x_m / MIL


def temperature(text, key: str = "") -> float:
    """Temperature in K from ``"60 degC"`` or ``"333 K"``; a bare number is refused."""
    if isinstance(text, bool) or isinstance(text, (int, float)):
        raise QtyError(f"{key or 'temperature'}: give a unit (for example \"{text} degC\")")
    return units.parse(text, "temperature")


def delta_t(text, key: str = "") -> float:
    """Temperature difference in K from ``"10 K"`` or ``"10 dK"``."""
    if isinstance(text, bool) or isinstance(text, (int, float)):
        raise QtyError(f"{key or 'temperature rise'}: give a unit (for example \"{text} K\")")
    v, u = _split(text)
    if u in ("K", "dK", "delta_K", "degC_rise"):
        return v
    raise QtyError(f"{key or 'temperature rise'}: {text!r} must be in K (a rise, not a temperature)")


def q(text, dim: str, key: str = "") -> float:
    """Generic quantity: numbers are refused except for dimensionless values."""
    if isinstance(text, bool):
        raise QtyError(f"{key}: boolean is not a quantity")
    if isinstance(text, (int, float)):
        if dim == "dimensionless":
            return float(text)
        raise QtyError(f"{key or dim}: give a unit (for example \"{text} {_example(dim)}\")")
    if dim == "length":
        return length(text, key)
    if dim == "temperature":
        return temperature(text, key)
    if dim == "temperature_difference":
        return delta_t(text, key)
    if dim == "thermal_resistance":
        v, u = _split(text)
        if u in ("K/W", "degC/W"):
            return v
        raise QtyError(f"{key}: {text!r} must be in K/W")
    if dim == "thermal_conductivity":
        v, u = _split(text)
        if u in ("W/m/K", "W/(m K)", "W/mK", "W/m-K"):
            return v
        raise QtyError(f"{key}: {text!r} must be in W/m/K")
    if dim in ("voltage", "current", "power"):
        v, u = _split(text)
        extra = {"voltage": {"mV": 1e-3, "kV": 1e3, "uV": 1e-6}, "current": {"uA": 1e-6, "kA": 1e3},
                 "power": {"uW": 1e-6}}[dim]
        if u in extra:
            return v * extra[u]
        return units.parse(text, dim)
    if dim == "resistance":
        v, u = _split(text)
        scale = {"ohm": 1.0, "Ohm": 1.0, "mohm": 1e-3, "mOhm": 1e-3, "kohm": 1e3, "kOhm": 1e3,
                 "Mohm": 1e6, "MOhm": 1e6}.get(u)
        if scale is None:
            raise QtyError(f"{key}: {text!r} unit must be ohm, mohm, kohm or Mohm")
        return v * scale
    if dim == "capacitance":
        v, u = _split(text)
        scale = {"F": 1.0, "uF": 1e-6, "µF": 1e-6, "nF": 1e-9, "pF": 1e-12}.get(u)
        if scale is None:
            raise QtyError(f"{key}: {text!r} unit must be F, uF, nF or pF")
        return v * scale
    return units.parse(text, dim)


def _example(dim: str) -> str:
    return {"length": "mm", "temperature": "degC", "power": "W", "current": "A",
            "voltage": "V", "resistance": "ohm", "time": "s"}.get(dim, "SI unit")
