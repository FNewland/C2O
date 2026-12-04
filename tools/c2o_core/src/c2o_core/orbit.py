"""Orbit geometry helpers for circular (or near-circular) Earth orbits.

All inputs and outputs in SI (m, s, rad). Times are timezone-aware ``datetime``
objects in UTC; the low-precision solar formula treats UTC as TT (the 69 s
difference moves the Sun by about 0.0008 deg, far below the formula's 1 arcmin
accuracy).

Methods and sources
-------------------
* Two-body period, J2 secular node rate and the sun-synchronous condition:
  standard results (e.g. Vallado, *Fundamentals of Astrodynamics*; any open
  orbital-mechanics course). The SSO condition matches the node rate to
  360 deg per mean tropical year (constants.SSO_NODE_RATE).
* Sun position: US Naval Observatory, "Computing Approximate Solar
  Coordinates" (aa.usno.navy.mil/faq/sun_approx), about 1 arcmin within two
  centuries of 2000. Coordinates are mean equator and equinox of date.
* Beta angle: beta = asin(s . h_hat), h_hat the orbit normal.
* Eclipse fraction, circular orbit: the satellite is in shadow when the angle
  psi between its position and the anti-Sun direction satisfies
  cos(psi) = cos(beta) cos(u) with psi < psi_lim; psi_lim = rho_E (cylindrical
  shadow) or rho_E - rho_S (conical umbra) or rho_E + rho_S (umbra + penumbra),
  rho_E = asin(R/r) the Earth's angular radius seen from the satellite and
  rho_S the Sun's. f = acos(cos(psi_lim)/cos(beta))/pi. For the cylindrical
  model this is the TOOL_MAP §2.3 form
  f = acos(sqrt(h^2 + 2 R h) / ((R + h) cos beta)) / pi.
* Earth view factor of a flat plate: the closed form for a differential planar
  element and a sphere (Howell, *A Catalog of Radiation Heat Transfer
  Configuration Factors*, element-to-sphere cases), with full-view,
  partial-view and no-view regimes.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Sequence

import numpy as np

from .constants import (AU, J2, MU_EARTH, R_EARTH_EQ, R_SUN, SSO_NODE_RATE, F_EARTH)

# ---------------------------------------------------------------------------
# two-body
# ---------------------------------------------------------------------------


def period(a_m: float, mu: float = MU_EARTH) -> float:
    """Keplerian period, s."""
    return 2.0 * math.pi * math.sqrt(a_m ** 3 / mu)


def mean_motion(a_m: float, mu: float = MU_EARTH) -> float:
    """Keplerian mean motion, rad/s."""
    return math.sqrt(mu / a_m ** 3)


def semi_major_axis_from_mean_motion(n_rad_s: float, mu: float = MU_EARTH) -> float:
    return (mu / n_rad_s ** 2) ** (1.0 / 3.0)


def circular_speed(r_m: float, mu: float = MU_EARTH) -> float:
    return math.sqrt(mu / r_m)


def ground_speed(alt_m: float, r_earth: float = R_EARTH_EQ, mu: float = MU_EARTH) -> float:
    """Speed of the sub-satellite point for a circular orbit (Earth rotation ignored), m/s."""
    r = r_earth + alt_m
    return circular_speed(r, mu) * r_earth / r


def earth_angular_radius(alt_m: float, r_earth: float = R_EARTH_EQ) -> float:
    """Angular radius rho of the Earth seen from altitude ``alt_m``, rad."""
    return math.asin(r_earth / (r_earth + alt_m))


def mean_ground_track_radius(i_rad: float, n: int = 20001) -> float:
    """Mean WGS-84 geocentric radius under the ground track of a circular orbit, m.

    Averages the ellipsoid radius over argument of latitude u, with geocentric
    latitude asin(sin i sin u). Used to turn a *mean geodetic altitude* (as in
    orbit.yaml) into a mean orbit radius.
    """
    a = float(R_EARTH_EQ)
    b = a * (1.0 - float(F_EARTH))
    u = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)
    phi = np.arcsin(math.sin(i_rad) * np.sin(u))
    r = a * b / np.sqrt((b * np.cos(phi)) ** 2 + (a * np.sin(phi)) ** 2)
    return float(r.mean())


# ---------------------------------------------------------------------------
# J2 secular rates and sun-synchronous orbits
# ---------------------------------------------------------------------------


def raan_rate(a_m: float, e: float, i_rad: float, mu: float = MU_EARTH,
              r_earth: float = R_EARTH_EQ, j2: float = J2) -> float:
    """J2 secular rate of the right ascension of the ascending node, rad/s.

    dOmega/dt = -3/2 n J2 (R/p)^2 cos i, with p = a(1 - e^2).
    """
    p = a_m * (1.0 - e * e)
    return -1.5 * mean_motion(a_m, mu) * j2 * (r_earth / p) ** 2 * math.cos(i_rad)


def sso_inclination(a_m: float, e: float = 0.0, mu: float = MU_EARTH,
                    r_earth: float = R_EARTH_EQ, j2: float = J2,
                    node_rate: float = SSO_NODE_RATE) -> float:
    """Inclination giving a J2 node rate of 360 deg per tropical year, rad."""
    p = a_m * (1.0 - e * e)
    c = -node_rate / (1.5 * mean_motion(a_m, mu) * j2 * (r_earth / p) ** 2)
    if abs(c) > 1.0:
        raise ValueError(f"no sun-synchronous inclination for a = {a_m:.0f} m")
    return math.acos(c)


# ---------------------------------------------------------------------------
# time and the Sun
# ---------------------------------------------------------------------------


def _utc(t: datetime) -> datetime:
    if t.tzinfo is None:
        raise ValueError("datetime must be timezone-aware (UTC)")
    return t.astimezone(timezone.utc)


def julian_date(t: datetime) -> float:
    """Julian date of a UTC datetime (UTC treated as TT for solar work)."""
    t = _utc(t)
    j2000 = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    return 2451545.0 + (t - j2000).total_seconds() / 86400.0


def gmst(t: datetime | float) -> float:
    """Greenwich mean sidereal time, rad in [0, 2 pi).

    ``t`` is a UTC datetime or a Julian date (UT1; UTC is used for UT1, an error
    under 0.9 s of rotation, 0.004 deg). IAU 1982 polynomial in degrees
    (Vallado, *Fundamentals of Astrodynamics*, eq. 3-45), the form used by the
    EOSAT-1 simulator, books/S4 and ``tools/adcsbud``.
    """
    jd = t if isinstance(t, (int, float)) else julian_date(t)
    d = float(jd) - 2451545.0
    T = d / 36525.0
    g = (280.46061837 + 360.98564736629 * d + 0.000387933 * T * T - T ** 3 / 38710000.0) % 360.0
    return math.radians(g)


def rot3(angle_rad: float) -> np.ndarray:
    """Passive (frame) rotation about axis 3: ``rot3(gmst(t)) @ r_eci`` is ECEF."""
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])


def eci_to_ecef(r_eci, t: datetime | float) -> np.ndarray:
    """Rotate a vector from ECI (TEME / mean of date, polar motion ignored) to ECEF by GMST."""
    return rot3(gmst(t)) @ np.asarray(r_eci, dtype=float)


def ecef_to_eci(r_ecef, t: datetime | float) -> np.ndarray:
    return rot3(gmst(t)).T @ np.asarray(r_ecef, dtype=float)


def decimal_year(t: datetime) -> float:
    """Decimal year of a UTC datetime (for IGRF secular variation)."""
    t = _utc(t)
    y0 = datetime(t.year, 1, 1, tzinfo=timezone.utc)
    y1 = datetime(t.year + 1, 1, 1, tzinfo=timezone.utc)
    return t.year + (t - y0).total_seconds() / (y1 - y0).total_seconds()


def magnetic_field_eci(r_eci, t: datetime, model: str = "igrf", nmax: int = 13) -> np.ndarray:
    """Geomagnetic field vector in ECI at ``r_eci`` (m) and UTC ``t``, T.

    ``model``: ``"igrf"`` (IGRF-14 to degree ``nmax``), ``"igrf_dipole"`` or
    ``"dipole"`` (axial); see :mod:`c2o_core.geomag`.
    """
    from . import geomag  # local import: geomag reads a shipped table
    R = rot3(gmst(t))
    b = geomag.field_ecef(R @ np.asarray(r_eci, dtype=float), decimal_year(t), model, nmax)
    return R.T @ b


def sun_ecliptic(t: datetime) -> tuple[float, float, float]:
    """(apparent ecliptic longitude rad, mean obliquity rad, distance m) by the USNO formula."""
    d = julian_date(t) - 2451545.0
    g = math.radians((357.529 + 0.98560028 * d) % 360.0)
    q = (280.459 + 0.98564736 * d) % 360.0
    lam = math.radians((q + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360.0)
    r_au = 1.00014 - 0.01671 * math.cos(g) - 0.00014 * math.cos(2 * g)
    eps = math.radians(23.439 - 0.00000036 * d)
    return lam, eps, r_au * float(AU)


def sun_vector_eci(t: datetime) -> np.ndarray:
    """Unit vector Earth -> Sun, equatorial frame of date (low precision)."""
    lam, eps, _ = sun_ecliptic(t)
    return np.array([math.cos(lam), math.cos(eps) * math.sin(lam),
                     math.sin(eps) * math.sin(lam)])


def sun_distance(t: datetime) -> float:
    return sun_ecliptic(t)[2]


def sun_ra_dec(t: datetime) -> tuple[float, float]:
    s = sun_vector_eci(t)
    return math.atan2(s[1], s[0]) % (2 * math.pi), math.asin(s[2])


def mean_sun_ra(t: datetime) -> float:
    """Right ascension of the mean Sun (mean longitude q), rad. LTAN uses the mean Sun."""
    d = julian_date(t) - 2451545.0
    return math.radians((280.459 + 0.98564736 * d) % 360.0)


def ltan_from_raan(raan_rad: float, t: datetime) -> float:
    """Local time of the ascending node (mean solar time), hours in [0, 24)."""
    return (12.0 + math.degrees(raan_rad - mean_sun_ra(t)) / 15.0) % 24.0


def raan_from_ltan(ltan_h: float, t: datetime) -> float:
    return (mean_sun_ra(t) + math.radians((ltan_h - 12.0) * 15.0)) % (2 * math.pi)


# ---------------------------------------------------------------------------
# beta angle
# ---------------------------------------------------------------------------


def orbit_normal(raan_rad: float, i_rad: float) -> np.ndarray:
    """Unit angular-momentum vector in the equatorial frame."""
    return np.array([math.sin(i_rad) * math.sin(raan_rad),
                     -math.sin(i_rad) * math.cos(raan_rad),
                     math.cos(i_rad)])


def beta_angle_from_sun(raan_rad: float, i_rad: float, s_hat: Sequence[float]) -> float:
    return math.asin(float(np.clip(np.dot(orbit_normal(raan_rad, i_rad), s_hat), -1, 1)))


def beta_angle(raan_rad: float, i_rad: float, t_utc: datetime) -> float:
    """Solar beta angle (rad): angle between the Sun vector and the orbit plane."""
    return beta_angle_from_sun(raan_rad, i_rad, sun_vector_eci(t_utc))


def beta_series(raan0_rad: float, i_rad: float, epoch: datetime, start: datetime,
                days: float, step_days: float = 1.0, raan_dot: float | None = None,
                a_m: float | None = None, e: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """Beta angle over time with the node drifting at ``raan_dot`` (rad/s).

    ``raan_dot`` defaults to the J2 rate at ``a_m`` (required then). Returns
    (days since ``start``, beta rad).
    """
    if raan_dot is None:
        if a_m is None:
            raise ValueError("give raan_dot or a_m")
        raan_dot = raan_rate(a_m, e, i_rad)
    n = int(math.floor(days / step_days)) + 1
    tdays = np.arange(n) * step_days
    out = np.empty(n)
    for k, dd in enumerate(tdays):
        t = start + timedelta(days=float(dd))
        raan = raan0_rad + raan_dot * (t - epoch).total_seconds()
        out[k] = beta_angle(raan, i_rad, t)
    return tdays, out


def beta_series_for(orbit, start: datetime | None = None, days: float = 365.0,
                    step_days: float = 1.0, raan_dot: float | None = None):
    """Beta series for an :class:`c2o_core.eosat1.OrbitSpec` (TLE RAAN at TLE epoch).

    The node rate defaults to the SGP4 secular rate when the ``sgp4`` package is
    installed, else to the J2 rate at the TLE mean-motion semi-major axis.
    """
    if raan_dot is None:
        try:
            from sgp4.api import Satrec, WGS84
            sat = Satrec.twoline2rv(orbit.tle1, orbit.tle2, WGS84)
            raan_dot = sat.nodedot / 60.0
        except ImportError:
            a = semi_major_axis_from_mean_motion(orbit.mean_motion_rev_day * 2 * math.pi / 86400)
            raan_dot = raan_rate(a, orbit.ecc, orbit.inc_rad)
    return beta_series(orbit.raan_rad, orbit.inc_rad, orbit.epoch, start or orbit.epoch,
                       days, step_days, raan_dot=raan_dot)


# ---------------------------------------------------------------------------
# eclipses
# ---------------------------------------------------------------------------


def shadow_limit_angle(alt_m: float, model: str = "cylindrical", r_earth: float = R_EARTH_EQ,
                       sun_distance_m: float = AU) -> float:
    """Half-angle psi_lim from the anti-Sun direction inside which the satellite is shadowed."""
    rho_e = earth_angular_radius(alt_m, r_earth)
    if model == "cylindrical":
        return rho_e
    rho_s = math.asin(float(R_SUN) / sun_distance_m)
    if model == "conical":          # umbra only
        return rho_e - rho_s
    if model == "penumbra":         # umbra + penumbra (any part of the Sun hidden)
        return rho_e + rho_s
    raise ValueError(f"unknown shadow model {model!r}")


def beta_star(alt_m: float, r_earth: float = R_EARTH_EQ, model: str = "cylindrical") -> float:
    """Beta above which a circular orbit has no eclipse, rad (= psi_lim)."""
    return shadow_limit_angle(alt_m, model, r_earth)


def eclipse_fraction(alt_m: float, beta_rad: float, model: str = "cylindrical",
                     r_earth: float = R_EARTH_EQ, sun_distance_m: float = AU) -> float:
    """Fraction of a circular orbit spent in shadow.

    ``model``: "cylindrical" (TOOL_MAP hand-check form), "conical" (umbra) or
    "penumbra" (umbra plus penumbra).
    """
    psi = shadow_limit_angle(alt_m, model, r_earth, sun_distance_m)
    cb = math.cos(beta_rad)
    if cb <= math.cos(psi):
        return 0.0
    return math.acos(math.cos(psi) / cb) / math.pi


def eclipse_duration(alt_m: float, beta_rad: float, model: str = "cylindrical",
                     r_earth: float = R_EARTH_EQ, mu: float = MU_EARTH) -> float:
    """Eclipse duration per orbit, s."""
    return eclipse_fraction(alt_m, beta_rad, model, r_earth) * period(r_earth + alt_m, mu)


def eclipse_fraction_numerical(alt_m: float, beta_rad: float, n: int = 200000,
                               r_earth: float = R_EARTH_EQ) -> float:
    """Independent route: sample a circular orbit in 3-D and test the cylinder condition.

    Sun along +X; orbit plane tilted so the Sun is ``beta`` out of it. A point is
    shadowed when it is behind the Earth (x < 0) and within R of the Sun line.
    """
    r = r_earth + alt_m
    u = (np.arange(n) + 0.5) * (2.0 * math.pi / n)
    # orbit plane: in-plane axes e1 (projection of Sun) and e2; normal tilted by beta
    e1 = np.array([math.cos(beta_rad), 0.0, -math.sin(beta_rad)])
    e2 = np.array([0.0, 1.0, 0.0])
    pos = r * (np.outer(np.cos(u), e1) + np.outer(np.sin(u), e2))
    behind = pos[:, 0] < 0.0
    perp = np.hypot(pos[:, 1], pos[:, 2])
    return float(np.mean(behind & (perp < r_earth)))


# ---------------------------------------------------------------------------
# Earth view factor of a flat plate
# ---------------------------------------------------------------------------


def albedo_view_factor_plate(cos_theta: float, h_ratio: float) -> float:
    """View factor from a flat plate to the Earth sphere.

    ``cos_theta``: cosine of the angle between the plate normal and nadir.
    ``h_ratio``: R/(R+h) = sin(rho). Full view for theta <= pi/2 - rho
    (F = cos theta sin^2 rho), none for theta >= pi/2 + rho, and the partial
    form in between (continuous at both ends).
    """
    ct = max(-1.0, min(1.0, float(cos_theta)))
    sr = float(h_ratio)
    if not 0.0 < sr < 1.0:
        raise ValueError("h_ratio must be R/(R+h) in (0, 1)")
    rho = math.asin(sr)
    theta = math.acos(ct)
    if theta <= math.pi / 2 - rho:
        return ct * sr * sr
    if theta >= math.pi / 2 + rho:
        return 0.0
    H = 1.0 / sr                      # (R+h)/R
    st = math.sin(theta)
    x = math.sqrt(H * H - 1.0)
    y = -x * ct / st                  # -sqrt(H^2-1) cot(theta)
    term1 = 0.5 - math.asin(max(-1.0, min(1.0, x / (H * st)))) / math.pi
    term2 = (ct * math.acos(max(-1.0, min(1.0, y)))
             - x * math.sqrt(max(0.0, 1.0 - H * H * ct * ct))) / (math.pi * H * H)
    return max(0.0, term1 + term2)


earth_view_factor_plate = albedo_view_factor_plate


def earth_view_factor_tumbling(h_ratio: float) -> float:
    """Orientation-averaged plate view factor (1 - cos rho)/2."""
    return 0.5 * (1.0 - math.sqrt(1.0 - h_ratio * h_ratio))


# ---------------------------------------------------------------------------
# optional SGP4
# ---------------------------------------------------------------------------


def propagate_sgp4(tle1: str, tle2: str, times: Sequence[datetime]):
    """Propagate a TLE with the ``sgp4`` package (MIT). Returns (r_m, v_m_s) arrays in TEME.

    Raises ImportError with a hint when ``sgp4`` is not installed.
    """
    try:
        from sgp4.api import Satrec, WGS72, jday
    except ImportError as exc:  # pragma: no cover
        raise ImportError("propagate_sgp4 needs the optional 'sgp4' package: "
                          "pip install c2o-core[sgp4]") from exc
    sat = Satrec.twoline2rv(tle1, tle2, WGS72)
    rs, vs = [], []
    for t in times:
        t = _utc(t)
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute,
                      t.second + t.microsecond * 1e-6)
        err, r, v = sat.sgp4(jd, fr)
        if err:
            raise RuntimeError(f"SGP4 error {err} at {t.isoformat()}")
        rs.append(r)
        vs.append(v)
    return np.array(rs) * 1e3, np.array(vs) * 1e3
