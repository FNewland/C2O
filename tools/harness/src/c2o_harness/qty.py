"""Quantities with units at the case-file boundary (TOOL_MAP principle 5).

``c2o_core.units.parse`` does the work; this module adds the harness units the core does
not carry yet (milliohm, megohm, kilovolt, picofarad, dB per metre) without changing the
core. Results are SI floats (ohm, V, F, dB/m).
"""
from __future__ import annotations

import re

from ._core import units

_NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
_RE = re.compile(rf"^\s*({_NUM})\s*(.*?)\s*$")

# unit -> (dimension, scale); forms of voltage are recorded separately by parse_voltage()
LOCAL: dict[str, tuple[str, float]] = {
    "mohm": ("resistance", 1e-3), "mΩ": ("resistance", 1e-3),
    "kohm": ("resistance", 1e3), "kΩ": ("resistance", 1e3),
    "Mohm": ("resistance", 1e6), "MΩ": ("resistance", 1e6),
    "Gohm": ("resistance", 1e9), "GΩ": ("resistance", 1e9),
    "mV": ("voltage", 1e-3), "kV": ("voltage", 1e3),
    "Vdc": ("voltage", 1.0), "VDC": ("voltage", 1.0),
    "Vrms": ("voltage", 1.0), "VAC": ("voltage", 1.0), "Vac": ("voltage", 1.0),
    "F": ("capacitance", 1.0), "nF": ("capacitance", 1e-9), "pF": ("capacitance", 1e-12),
    "uF": ("capacitance", 1e-6), "µF": ("capacitance", 1e-6),
    "pF/m": ("capacitance_per_length", 1e-12), "nF/m": ("capacitance_per_length", 1e-9),
    "dB/m": ("attenuation", 1.0), "dB": ("db", 1.0),
}
AC_FORMS = {"Vrms", "VAC", "Vac"}


class QuantityError(ValueError):
    pass


BARE_OK = {"dimensionless", "db"}


def parse(text, dim: str) -> float:
    """``"8 mohm"`` -> 0.008 (dim "resistance"). A bare number is accepted only for a
    dimensionless quantity or a decibel value: ``0.5`` for a length is refused, because the
    reader cannot tell metres from millimetres (TOOL_MAP principle 5)."""
    if isinstance(text, bool):
        raise QuantityError("boolean is not a quantity")
    if isinstance(text, (int, float)):
        if dim in BARE_OK:
            return float(text)
        raise QuantityError(f"{text!r}: give a unit for this {dim} (for example \"{text} ...\")")
    m = _RE.match(str(text))
    if m and m.group(2) in LOCAL:
        udim, scale = LOCAL[m.group(2)]
        if udim != dim:
            raise QuantityError(f"{text!r}: unit {m.group(2)!r} has dimension {udim!r}, expected {dim!r}")
        return float(m.group(1)) * scale
    try:
        return units.parse(text, dim)
    except Exception as exc:  # c2o_core.units.UnitError
        raise QuantityError(str(exc)) from exc


def parse_voltage(text) -> tuple[float, str]:
    """Voltage and its form: ``"600 Vrms"`` -> (600.0, "ac_rms"); ``"1500 Vdc"`` -> (1500.0, "dc")."""
    v = parse(text, "voltage")
    m = _RE.match(str(text)) if isinstance(text, str) else None
    form = "ac_rms" if (m and m.group(2) in AC_FORMS) else "dc"
    return v, form


def opt(d: dict, key: str, dim: str, default=None):
    """``parse(d[key], dim)`` when present, else ``default`` (parsed if it is a string)."""
    if key in d and d[key] is not None:
        return parse(d[key], dim)
    if isinstance(default, str):
        return parse(default, dim)
    return default


def c_to_k(c: float) -> float:
    return c + 273.15
