"""Unit conversion at the boundary.

Every quantity inside the C2O tools is a plain float in base SI (m, kg, s, K,
W, J, rad, Pa, Hz). Strings carrying units are converted on the way in with
:func:`parse`; values are converted for display on the way out with :func:`to`.

Rules (TOOL_MAP.md section 1, principle 5):

* ``parse("513 km", "length") -> 513000.0``; the dimension is checked.
* Acceleration in ``g`` (and ``grms``) is refused by :func:`parse`: the caller
  multiplies by :data:`g0` explicitly so that the choice of g is visible.
  :func:`to` may still print in ``g``.
* Temperatures are K internally; ``degC`` is an offset unit.
* Decibel quantities are not units here: use :func:`db` / :func:`undb` and name
  the variable ``*_db``, ``*_dbw``, ``*_dbi``.
"""
from __future__ import annotations

import math
import re

Q = float  # all quantities are SI floats

#: Standard acceleration of gravity, m/s^2 (exact; 3rd CGPM, 1901).
g0 = 9.80665

# unit -> (dimension, scale, offset): SI = value * scale + offset
_UNITS: dict[str, tuple[str, float, float]] = {}


def _add(dim: str, names: tuple[str, ...], scale: float, offset: float = 0.0) -> None:
    for n in names:
        _UNITS[n] = (dim, scale, offset)


_add("dimensionless", ("", "1", "-"), 1.0)
_add("dimensionless", ("%", "pct"), 0.01)
_add("dimensionless", ("ppm",), 1e-6)
_add("length", ("m",), 1.0)
_add("length", ("km",), 1e3)
_add("length", ("cm",), 1e-2)
_add("length", ("mm",), 1e-3)
_add("length", ("um", "µm"), 1e-6)
_add("length", ("nm",), 1e-9)
_add("length", ("au", "AU"), 149597870700.0)
_add("mass", ("kg",), 1.0)
_add("mass", ("g_mass", "gram"), 1e-3)  # "g" is reserved for acceleration
_add("time", ("s",), 1.0)
_add("time", ("ms",), 1e-3)
_add("time", ("us", "µs"), 1e-6)
_add("time", ("min",), 60.0)
_add("time", ("h", "hr"), 3600.0)
_add("time", ("d", "day", "days"), 86400.0)
_add("time", ("yr", "year", "years"), 365.25 * 86400.0)  # Julian year
_add("angle", ("rad",), 1.0)
_add("angle", ("mrad",), 1e-3)
_add("angle", ("urad", "µrad"), 1e-6)
_add("angle", ("deg", "°"), math.pi / 180.0)
_add("angle", ("arcmin",), math.pi / 180.0 / 60.0)
_add("angle", ("arcsec",), math.pi / 180.0 / 3600.0)
_add("temperature", ("K",), 1.0)
_add("temperature", ("degC", "°C", "C"), 1.0, 273.15)
_add("temperature_difference", ("dK", "delta_K"), 1.0)
_add("power", ("W",), 1.0)
_add("power", ("mW",), 1e-3)
_add("power", ("kW",), 1e3)
_add("energy", ("J",), 1.0)
_add("energy", ("kJ",), 1e3)
_add("energy", ("Wh",), 3600.0)
_add("energy", ("kWh",), 3.6e6)
_add("area", ("m2", "m^2"), 1.0)
_add("area", ("cm2", "cm^2"), 1e-4)
_add("area", ("mm2", "mm^2"), 1e-6)
_add("volume", ("m3", "m^3"), 1.0)
_add("volume", ("cm3", "cm^3"), 1e-6)
_add("volume", ("L", "l"), 1e-3)
_add("frequency", ("Hz",), 1.0)
_add("frequency", ("kHz",), 1e3)
_add("frequency", ("MHz",), 1e6)
_add("frequency", ("GHz",), 1e9)
_add("pressure", ("Pa",), 1.0)
_add("pressure", ("kPa",), 1e3)
_add("pressure", ("MPa",), 1e6)
_add("pressure", ("bar",), 1e5)
_add("pressure", ("mbar",), 1e2)
_add("velocity", ("m/s",), 1.0)
_add("velocity", ("km/s",), 1e3)
_add("acceleration", ("m/s2", "m/s^2"), 1.0)
_add("force", ("N",), 1.0)
_add("force", ("mN",), 1e-3)
_add("torque", ("N m", "N*m", "Nm"), 1.0)
_add("torque", ("mN m", "mN*m", "mNm"), 1e-3)
_add("angular_momentum", ("N m s", "N*m*s", "Nms"), 1.0)
_add("angular_momentum", ("mN m s", "mN*m*s", "mNms"), 1e-3)
_add("angular_rate", ("rad/s",), 1.0)
_add("angular_rate", ("deg/s",), math.pi / 180.0)
_add("angular_rate", ("deg/day",), math.pi / 180.0 / 86400.0)
_add("data_rate", ("bps", "bit/s"), 1.0)
_add("data_rate", ("kbps",), 1e3)
_add("data_rate", ("Mbps",), 1e6)
_add("data", ("bit",), 1.0)
_add("data", ("B", "byte"), 8.0)
_add("data", ("MB",), 8e6)
_add("data", ("GB",), 8e9)
_add("magnetic_dipole", ("A m2", "A*m2", "Am2", "A m^2"), 1.0)
_add("inertia", ("kg m2", "kg*m2", "kgm2", "kg m^2"), 1.0)
_add("specific_heat", ("J/kg/K",), 1.0)
_add("conductance", ("W/K",), 1.0)
_add("irradiance", ("W/m2", "W/m^2"), 1.0)
_add("density", ("kg/m3", "kg/m^3"), 1.0)
_add("voltage", ("V",), 1.0)
_add("current", ("A",), 1.0)
_add("current", ("mA",), 1e-3)
_add("charge", ("Ah",), 3600.0)
_add("resistance", ("ohm", "Ohm", "Ω"), 1.0)

# --- added 2026-12-04 at the request of the first seven tool builders -------------
# Thermal (thermnet, powerbal, struct)
_add("heat_capacity", ("J/K", "J/degC"), 1.0)
_add("heat_capacity", ("kJ/K",), 1e3)
_add("thermal_conductivity", ("W/m/K", "W/(m K)", "W/(m*K)", "W/m K", "W/mK"), 1.0)
_add("per_temperature", ("1/K", "/K", "K^-1", "1/degC"), 1.0)  # CTE, power temperature coefficient
_add("per_temperature", ("ppm/K", "ppm/degC"), 1e-6)
_add("temperature_rate", ("K/s",), 1.0)
_add("temperature_rate", ("K/min", "degC/min"), 1.0 / 60.0)
_add("temperature_rate", ("K/h", "degC/h"), 1.0 / 3600.0)
_add("density", ("g/cm3", "g/cm^3"), 1e3)
_add("areal_density", ("kg/m2", "kg/m^2"), 1.0)
_add("areal_density", ("g/m2", "g/m^2"), 1e-3)
_add("areal_density", ("g/cm2", "g/cm^2"), 10.0)
_add("linear_density", ("kg/m",), 1.0)
_add("linear_density", ("g/m",), 1e-3)
# Structures (struct, testlevels)
_add("pressure", ("GPa",), 1e9)
_add("force", ("kN",), 1e3)
_add("force", ("uN", "µN"), 1e-6)
_add("stiffness", ("N/m",), 1.0)
_add("stiffness", ("kN/m",), 1e3)
_add("stiffness", ("N/mm",), 1e3)
_add("stiffness", ("kN/mm",), 1e6)
_add("flexural_rigidity", ("N m^2", "N m2", "N*m2", "N*m^2", "Nm2", "Nm^2"), 1.0)
_add("second_moment", ("m4", "m^4"), 1.0)
_add("second_moment", ("cm4", "cm^4"), 1e-8)
_add("second_moment", ("mm4", "mm^4"), 1e-12)
# AOCS (adcsbud)
_add("angular_rate", ("rpm",), 2.0 * math.pi / 60.0)
_add("angular_rate", ("arcsec/s",), math.pi / 180.0 / 3600.0)
_add("angular_rate_per_temperature", ("rad/s/K",), 1.0)
_add("angular_rate_per_temperature", ("deg/s/K",), math.pi / 180.0)
_add("magnetic_field", ("T",), 1.0)
_add("magnetic_field", ("mT",), 1e-3)
_add("magnetic_field", ("uT", "µT"), 1e-6)
_add("magnetic_field", ("nT",), 1e-9)
_add("torque", ("uN m", "uN*m", "uNm", "µN m", "µN*m", "µNm"), 1e-6)
_add("rate", ("1/s", "/s", "s^-1"), 1.0)  # gains, decay constants (not Hz)
# Data volume: binary multiples, alongside the decimal MB / GB above
_add("data", ("KiB",), 8.0 * 1024)
_add("data", ("MiB",), 8.0 * 1024 ** 2)
_add("data", ("GiB",), 8.0 * 1024 ** 3)
_add("data", ("kB",), 8e3)
_add("irradiance", ("W/cm2", "W/cm^2"), 1e4)

#: Dimension names other tools already use, mapped to the names above.
DIM_ALIASES: dict[str, str] = {
    "expansion": "per_temperature",
    "temperature_coefficient": "per_temperature",
    "cte": "per_temperature",
    "magnetic_flux_density": "magnetic_field",
    "thermal_capacitance": "heat_capacity",
    "capacitance_thermal": "heat_capacity",
    "conductivity": "thermal_conductivity",
    "inverse_time": "rate",
    "gain_rate": "rate",
    "mass_per_area": "areal_density",
    "mass_per_length": "linear_density",
    "area_moment": "second_moment",
    "second_moment_of_area": "second_moment",
}


def canonical_dim(dim: str) -> str:
    """The dimension name used inside this module (resolves :data:`DIM_ALIASES`)."""
    return DIM_ALIASES.get(dim, dim)


#: SI unit name of each dimension (what :func:`parse` returns a float in).
SI_UNIT: dict[str, str] = {
    "dimensionless": "", "length": "m", "mass": "kg", "time": "s", "angle": "rad",
    "temperature": "K", "temperature_difference": "K", "power": "W", "energy": "J",
    "area": "m2", "volume": "m3", "frequency": "Hz", "pressure": "Pa", "velocity": "m/s",
    "acceleration": "m/s2", "force": "N", "torque": "N m", "angular_momentum": "N m s",
    "angular_rate": "rad/s", "data_rate": "bps", "data": "bit", "magnetic_dipole": "A m2",
    "inertia": "kg m2", "specific_heat": "J/kg/K", "conductance": "W/K",
    "irradiance": "W/m2", "density": "kg/m3", "voltage": "V", "current": "A",
    "charge": "C", "resistance": "ohm", "heat_capacity": "J/K",
    "thermal_conductivity": "W/m/K", "per_temperature": "1/K", "temperature_rate": "K/s",
    "areal_density": "kg/m2", "linear_density": "kg/m", "stiffness": "N/m",
    "flexural_rigidity": "N m^2", "second_moment": "m4", "magnetic_field": "T",
    "rate": "1/s", "angular_rate_per_temperature": "rad/s/K",
}

# display-only units (accepted by to(), refused by parse())
_DISPLAY_ONLY: dict[str, tuple[str, float]] = {"g": ("acceleration", g0)}
_REFUSED = {"g", "grms", "gn", "G"}

_NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
_RE = re.compile(rf"^\s*({_NUM})\s*(.*?)\s*$")


class UnitError(ValueError):
    """Unknown unit, wrong dimension or an ambiguous value."""


def dimension_of(unit: str) -> str:
    """Return the dimension name of ``unit`` (raises :class:`UnitError`)."""
    if unit in _UNITS:
        return _UNITS[unit][0]
    if unit in _DISPLAY_ONLY:
        return _DISPLAY_ONLY[unit][0]
    raise UnitError(f"unknown unit {unit!r}")


def known_units(dim: str | None = None) -> list[str]:
    dim = canonical_dim(dim) if dim else dim
    return sorted(u for u, (d, _, _) in _UNITS.items() if dim is None or d == dim)


def si_unit(dim: str) -> str:
    """SI unit name of a dimension (``"magnetic_field"`` -> ``"T"``)."""
    try:
        return SI_UNIT[canonical_dim(dim)]
    except KeyError:
        raise UnitError(f"unknown dimension {dim!r}") from None


def convert(value: float, unit: str) -> float:
    """Convert ``value`` given in ``unit`` to SI."""
    if unit in _REFUSED:
        raise UnitError(
            f"unit {unit!r} refused: multiply by c2o_core.units.g0 explicitly "
            "(TOOL_MAP principle 5)")
    try:
        _, scale, offset = _UNITS[unit]
    except KeyError:
        raise UnitError(f"unknown unit {unit!r}") from None
    return float(value) * scale + offset


def parse(text: str | float | int, dim: str) -> float:
    """Parse ``"513 km"`` (or a bare SI number) into an SI float of dimension ``dim``.

    A bare int/float is taken as already SI. A string without a unit is accepted
    only for ``dim == "dimensionless"``. ``dim`` may be an alias from
    :data:`DIM_ALIASES` (``"expansion"`` means ``"per_temperature"``). For
    ``dim="temperature_difference"`` a kelvin value is accepted (``"10 K"``);
    ``"10 degC"`` is refused because degC is an offset unit.
    """
    dim = canonical_dim(dim)
    if isinstance(text, bool):
        raise UnitError("boolean is not a quantity")
    if isinstance(text, (int, float)):
        return float(text)
    m = _RE.match(str(text))
    if not m:
        raise UnitError(f"cannot parse quantity {text!r}")
    number, unit = float(m.group(1)), m.group(2)
    if unit in _REFUSED:
        raise UnitError(
            f"{text!r}: unit {unit!r} refused; convert g explicitly with c2o_core.units.g0")
    if unit == "" and dim != "dimensionless":
        raise UnitError(f"{text!r}: a unit is required for dimension {dim!r}")
    if unit not in _UNITS:
        raise UnitError(f"{text!r}: unknown unit {unit!r}")
    udim = _UNITS[unit][0]
    if udim != dim and not (dim == "temperature_difference" and udim == "temperature"
                            and _UNITS[unit][2] == 0.0):
        raise UnitError(f"{text!r}: unit {unit!r} has dimension {udim!r}, expected {dim!r}")
    return convert(number, unit)


def to(value: float, unit: str) -> float:
    """Convert an SI ``value`` to the display ``unit`` (``"degC"``, ``"km"``, ``"g"``...)."""
    if unit in _DISPLAY_ONLY:
        return float(value) / _DISPLAY_ONLY[unit][1]
    try:
        _, scale, offset = _UNITS[unit]
    except KeyError:
        raise UnitError(f"unknown unit {unit!r}") from None
    return (float(value) - offset) / scale


def db(x: float) -> float:
    """Power ratio to decibels: 10 log10(x)."""
    if x <= 0:
        raise ValueError("db() needs a positive power ratio")
    return 10.0 * math.log10(x)


def undb(x_db: float) -> float:
    """Decibels to power ratio: 10^(x/10)."""
    return 10.0 ** (x_db / 10.0)


def dbw(p_w: float) -> float:
    """Power in W to dBW."""
    return db(p_w)


def dbm(p_w: float) -> float:
    """Power in W to dBm."""
    return db(p_w) + 30.0
