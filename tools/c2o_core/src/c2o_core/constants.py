"""Physical and geodetic constants, each with its source.

Every constant is a :class:`Constant`, a ``float`` subclass that also carries
``unit`` and ``source``, so it can be used directly in arithmetic and still be
cited in a NUMBERS.md row. :func:`table` lists them all.

Agreement with SpaceCDF (MIT, ``design/packages/spacecdf-common``) is asserted
by ``tests/test_constants.py``, which parses those source files as text.
The GPL simulator in ``sim/`` is not read (only its YAML configs are).
"""
from __future__ import annotations

import math


class Constant(float):
    """A float with a unit and a source citation."""

    unit: str
    source: str
    name: str

    def __new__(cls, value: float, unit: str, source: str, name: str = ""):
        obj = super().__new__(cls, value)
        obj.unit = unit
        obj.source = source
        obj.name = name
        return obj

    def __reduce__(self):
        return (Constant, (float(self), self.unit, self.source, self.name))


_SI2019 = "SI Brochure 9th ed. (BIPM 2019), exact defining constant; CODATA 2018"
_WGS84 = ("NGA.STND.0036_1.0.0_WGS84, World Geodetic System 1984 (NGA, 2014), "
          "defining parameter")
_EGM96 = ("WGS-84 / EGM96 normalised coefficient (NGA.STND.0036 2014; Lemoine et al. "
          "1998, NASA/TP-1998-206861), J_n = -sqrt(2n+1) * Cbar_n0")

# --- exact SI defining constants -------------------------------------------
C_LIGHT = Constant(299792458.0, "m/s", _SI2019, "C_LIGHT")
K_BOLTZMANN = Constant(1.380649e-23, "J/K", _SI2019, "K_BOLTZMANN")
H_PLANCK = Constant(6.62607015e-34, "J s", _SI2019, "H_PLANCK")
#: Stefan-Boltzmann constant, derived exactly from h, c, k (CODATA 2018 value).
SIGMA_SB = Constant(5.670374419e-8, "W m^-2 K^-4",
                    "CODATA 2018 recommended value (exact to the digits shown, "
                    "derived from h, c, k)", "SIGMA_SB")
G0 = Constant(9.80665, "m/s^2", "3rd CGPM (1901), standard acceleration of gravity, exact",
              "G0")

# --- Earth: WGS-84 / IERS ------------------------------------------------------
MU_EARTH = Constant(3.986004418e14, "m^3/s^2",
                    _WGS84 + "; same value in IERS Conventions (2010) TN36 Table 1.1",
                    "MU_EARTH")
R_EARTH_EQ = Constant(6378137.0, "m", _WGS84 + " (semi-major axis a)", "R_EARTH_EQ")
F_EARTH = Constant(1.0 / 298.257223563, "-", _WGS84 + " (flattening 1/f)", "F_EARTH")
R_EARTH_POLAR = Constant(6378137.0 * (1.0 - 1.0 / 298.257223563), "m",
                         "derived from WGS-84 a and f", "R_EARTH_POLAR")
#: IUGG mean radius R1 = (2a + b)/3 of the GRS80/WGS-84 ellipsoid.
R_EARTH_MEAN = Constant(6371008.8, "m",
                        "IUGG mean radius R1 = (2a+b)/3 (Moritz, Geodetic Reference "
                        "System 1980, Bull. Geod. 54, 1980)", "R_EARTH_MEAN")
OMEGA_EARTH = Constant(7.292115e-5, "rad/s", _WGS84 + " (nominal mean angular velocity)",
                       "OMEGA_EARTH")
J2 = Constant(1.08262668e-3, "-", _EGM96 + "; EGM96 tide-free Cbar_20 = -4.84165371736e-4", "J2")
J3 = Constant(-2.53265649e-6, "-", _EGM96 + "; Cbar_30 = 9.57254173792e-7", "J3")
J4 = Constant(-1.61962159e-6, "-", _EGM96 + "; Cbar_40 = 5.39873863789e-7", "J4")

# --- Sun and time --------------------------------------------------------------
AU = Constant(149597870700.0, "m", "IAU 2012 Resolution B2 (exact)", "AU")
R_SUN = Constant(6.957e8, "m", "IAU 2015 Resolution B3, nominal solar radius", "R_SUN")
SOLAR_CONSTANT_1AU = Constant(
    1361.0, "W/m^2",
    "IAU 2015 Resolution B3 nominal total solar irradiance (Prsa et al. 2016, AJ 152:41, "
    "arXiv:1605.09788); measured 1360.8 +/- 0.5 W/m^2 at solar minimum (Kopp & Lean 2011, "
    "GRL 38, L01706)", "SOLAR_CONSTANT_1AU")
TROPICAL_YEAR_D = Constant(365.2421897, "d",
                           "mean tropical year at J2000 (Laskar 1986, A&A 157, 59)",
                           "TROPICAL_YEAR_D")
#: Mean motion of the mean Sun: the node rate a sun-synchronous orbit must match.
SSO_NODE_RATE = Constant(2.0 * math.pi / (365.2421897 * 86400.0), "rad/s",
                         "2*pi per mean tropical year (= 0.98565 deg/day)", "SSO_NODE_RATE")
JD_J2000 = Constant(2451545.0, "d", "Julian date of J2000.0 (2000-01-01T12:00 TT)",
                    "JD_J2000")


def table() -> list[Constant]:
    """All constants in this module, in definition order."""
    return [v for v in globals().values() if isinstance(v, Constant)]


def as_markdown() -> str:
    rows = ["| Name | Value | Unit | Source |", "|---|---|---|---|"]
    for c in table():
        rows.append(f"| `{c.name}` | {float(c):.12g} | {c.unit} | {c.source} |")
    return "\n".join(rows) + "\n"
