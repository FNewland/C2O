"""Quantities at the boundary: ``c2o_core.units.parse`` plus the few units this tool needs
that the core does not define (spectral radiance and binary data sizes).

Internal units (TOOL_MAP principle 5): spectral radiance in W m^-3 sr^-1 (per metre of
wavelength), so ``L * width`` is a band radiance in W m^-2 sr^-1; data volumes in bit.

Accepted spectral-radiance units (``1 W/m2/um/sr`` = 1e6 SI):

* ``W/m2/um/sr`` (also ``W m-2 um-1 sr-1``, ``W/m^2/um/sr``) - IOCCG Report 13 Table 4.1
* ``mW/cm2/um/sr`` (also ``mW cm-2 um-1 sr-1``)              - PACE SDT report Appendix II
* ``W/m2/nm/sr``, ``uW/cm2/nm/sr``

Binary data sizes ``KiB``, ``MiB``, ``GiB`` are added to the core's decimal ``B``/``MB``/``GB``.
A bare number for a dimensional quantity is refused (write the unit).
"""
from __future__ import annotations

import re

from ._core import units

RADIANCE_UNITS: dict[str, float] = {}


def _add_radiance(names: tuple[str, ...], scale: float) -> None:
    for n in names:
        RADIANCE_UNITS[n] = scale


_add_radiance(("W/m2/um/sr", "W/m^2/um/sr", "W m-2 um-1 sr-1", "W/m2/µm/sr", "W m-2 µm-1 sr-1"), 1e6)
_add_radiance(("mW/cm2/um/sr", "mW/cm^2/um/sr", "mW cm-2 um-1 sr-1", "mW/cm2/µm/sr",
               "mW cm-2 µm-1 sr-1"), 1e-3 * 1e4 * 1e6)
_add_radiance(("W/m2/nm/sr", "W m-2 nm-1 sr-1"), 1e9)
_add_radiance(("uW/cm2/nm/sr", "µW/cm2/nm/sr", "uW cm-2 nm-1 sr-1"), 1e-6 * 1e4 * 1e9)
_add_radiance(("W/m3/sr", "W m-3 sr-1"), 1.0)

DATA_BINARY = {"KiB": 8 * 1024.0, "MiB": 8 * 1024.0 ** 2, "GiB": 8 * 1024.0 ** 3}

_NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
_RE = re.compile(rf"^\s*({_NUM})\s*(.*?)\s*$")


class QuantityError(ValueError):
    pass


def parse(text, dim: str) -> float:
    """Parse ``"443 nm"``, ``"70.2 W/m2/um/sr"``, ``"4 MiB"`` ... into SI.

    ``dim`` is a ``c2o_core.units`` dimension or ``"spectral_radiance"``. Bare numbers are
    accepted only for ``"dimensionless"``.
    """
    if isinstance(text, bool):
        raise QuantityError("a boolean is not a quantity")
    if isinstance(text, (int, float)):
        if dim == "dimensionless":
            return float(text)
        raise QuantityError(f"{text!r}: give a unit for a {dim} quantity")
    m = _RE.match(str(text))
    if not m:
        raise QuantityError(f"cannot parse quantity {text!r}")
    num, unit = float(m.group(1)), m.group(2)
    if dim == "spectral_radiance":
        if unit not in RADIANCE_UNITS:
            raise QuantityError(f"{text!r}: unknown spectral-radiance unit {unit!r}; "
                                f"use one of {sorted(RADIANCE_UNITS)}")
        return num * RADIANCE_UNITS[unit]
    if dim == "data" and unit in DATA_BINARY:
        return num * DATA_BINARY[unit]
    try:
        return units.parse(str(text), dim)
    except units.UnitError as exc:
        raise QuantityError(str(exc)) from None


def radiance_to(value_si: float, unit: str = "W/m2/um/sr") -> float:
    return value_si / RADIANCE_UNITS[unit]


#: spectral radiance display unit used in tables (IOCCG-13 / NUMBERS.md convention)
L_UNIT = "W m-2 um-1 sr-1"
L_SCALE = 1e6
