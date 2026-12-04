"""Radiation working units and their parsing at the case-file boundary.

TOOL_MAP principle 5 asks for SI floats inside every tool. Radiation transport
data (NIST PSTAR/ESTAR, AE-8/AP-8, ESP, NIEL tables, SHIELDOSE-2) and every
standard the volumes cite (ECSS-E-ST-10-04, -10-12) are written in MeV, g/cm2,
cm^-2 and rad(Si). Converting them to J, kg/m2, m^-2 and Gy inside the
transport loops would make each table lookup a source of unit slips, so this
tool keeps the working units below, in keys that carry the unit in the name
(``_mev``, ``_g_cm2``, ``_cm2``, ``_rad``), and converts at the boundary:

=====================  =====================  ===============================
quantity               working unit           accepted strings
=====================  =====================  ===============================
kinetic energy         MeV (per nucleon for   "50 MeV", "300 keV", "1 GeV"
                       ions: MeV/n)
areal density          g/cm2                  "0.675 g/cm2", "6.75 kg/m2",
                                              "2.5 mm Al" (x 2.70 g/cm3),
                                              "100 um Pyrex" (x 2.23 g/cm3)
length / time          SI (c2o_core.units)    "2.5 mm", "3 yr", "7 d"
dose                   rad(Si)                "2.9 krad", "29 Gy", "100 rad"
LET                    MeV cm2/mg             "40 MeV cm2/mg"
fluence / flux         cm^-2, cm^-2 s^-1      bare numbers in keys *_cm2*
=====================  =====================  ===============================

``to_si_dose(rad)`` and friends give the SI value where a caller needs it
(1 rad = 0.01 Gy = 0.01 J/kg).
"""
from __future__ import annotations

import re

from ._core import units as _u

YEAR_S = 365.25 * 86400.0          # Julian year, as c2o_core.units "yr"
MEV_J = 1.602176634e-13            # J per MeV (exact, 2019 SI)
RAD_PER_MEV_G = MEV_J * 1e3 / 1e-2  # rad per (MeV/g) = 1.602176634e-8

#: Densities used to turn a thickness into an areal density (g/cm3).
#: Al 2.70 is EOSAT1_EXTENSIONS X-1 (books/D3); NIST tabulates 2.699.
DENSITY_G_CM3 = {"Al": 2.70, "Si": 2.329, "W": 19.3, "Ta": 16.65, "Pyrex": 2.23,
                 "SiO2": 2.32, "PE": 0.94, "GaAs": 5.32, "Cu": 8.96}

_ENERGY = {"eV": 1e-6, "keV": 1e-3, "MeV": 1.0, "GeV": 1e3}
_AREAL = {"g/cm2": 1.0, "g/cm^2": 1.0, "mg/cm2": 1e-3, "mg/cm^2": 1e-3, "kg/m2": 0.1, "kg/m^2": 0.1}
_DOSE = {"rad": 1.0, "krad": 1e3, "Mrad": 1e6, "Gy": 100.0, "mGy": 0.1, "kGy": 1e5}
_LET = {"MeV cm2/mg": 1.0, "MeV cm^2/mg": 1.0, "MeV*cm2/mg": 1.0}
_RE = re.compile(r"^\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s*(.*?)\s*$")


class RadUnitError(ValueError):
    pass


def _split(text) -> tuple[float, str]:
    if isinstance(text, bool):
        raise RadUnitError("boolean is not a quantity")
    if isinstance(text, (int, float)):
        raise RadUnitError(f"{text!r}: give a unit (for example \"{text} MeV\")")
    m = _RE.match(str(text))
    if not m:
        raise RadUnitError(f"cannot parse quantity {text!r}")
    return float(m.group(1)), m.group(2)


def energy_mev(text) -> float:
    """``"50 MeV"`` -> 50.0; ``"300 keV"`` -> 0.3."""
    v, u = _split(text)
    if u not in _ENERGY:
        raise RadUnitError(f"{text!r}: energy unit must be one of {sorted(_ENERGY)}")
    return v * _ENERGY[u]


def areal_g_cm2(text, material: str | None = None) -> float:
    """Areal density in g/cm2 from ``"0.675 g/cm2"``, ``"6.75 kg/m2"`` or a
    thickness with a material, ``"2.5 mm Al"``. A thickness without a material
    uses ``material`` (refused if neither is given)."""
    v, u = _split(text)
    if u in _AREAL:
        return v * _AREAL[u]
    parts = u.split()
    if len(parts) == 2 and parts[1] in DENSITY_G_CM3:
        unit, mat = parts
    elif len(parts) == 1 and material:
        unit, mat = parts[0], material
    else:
        raise RadUnitError(f"{text!r}: give g/cm2, kg/m2 or a thickness with a material "
                           f"(\"2.5 mm Al\"; known: {sorted(DENSITY_G_CM3)})")
    if mat not in DENSITY_G_CM3:
        raise RadUnitError(f"{text!r}: unknown material {mat!r}")
    t_cm = _u.parse(f"{v} {unit}", "length") * 100.0
    return t_cm * DENSITY_G_CM3[mat]


def dose_rad(text) -> float:
    v, u = _split(text)
    if u not in _DOSE:
        raise RadUnitError(f"{text!r}: dose unit must be one of {sorted(_DOSE)}")
    return v * _DOSE[u]


def let_mev_cm2_mg(text) -> float:
    v, u = _split(text)
    if u not in _LET:
        raise RadUnitError(f"{text!r}: LET unit must be MeV cm2/mg")
    return v


def years(text) -> float:
    """Duration in (Julian) years from ``"3 yr"``, ``"180 d"``, ``"1000 h"``."""
    return _u.parse(text, "time") / YEAR_S


def to_si_dose(rad: float) -> float:
    """rad -> Gy (J/kg)."""
    return rad * 0.01


def mm_al(g_cm2: float) -> float:
    """Areal density -> mm of aluminium at 2.70 g/cm3 (X-1 convention)."""
    return g_cm2 / DENSITY_G_CM3["Al"] * 10.0


def g_cm2_al(mm: float) -> float:
    return mm / 10.0 * DENSITY_G_CM3["Al"]
