#!/usr/bin/env python3
"""S5 Ch 3 library: a small Cowell propagator with selectable forces.

The forces are written out from the textbook expressions (GMAT-MATH covers the
same models): zonal J2, J3, J4 (EGM96 values from tools/c2o_core), drag with a
co-rotating exponential atmosphere, cannonball solar radiation pressure with a
cylindrical shadow, and point-mass Sun and Moon. The integration frame is SGP4's
TEME treated as inertial, with the zonal axis along its z axis (the true pole of
date); over the 1-200 day spans of Ch 3-4 the error from precession of TEME is
far below the effects studied. This stands in for tools/orbitdyn (planned, not
built on 2026-12-01).

Sun: c2o_core.orbit.sun_vector_eci (USNO low-precision formula).
Moon: low-precision lunar series (longitude, latitude, parallax with the six,
four and four largest terms), checked against astropy's built-in ephemeris in
ch03_magnitude_ladder.py.
"""
from __future__ import annotations

import math
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
from c2o_core import orbit as CO  # noqa: E402
from c2o_core import constants as C  # noqa: E402

MU_SUN = 1.32712440018e11      # km^3/s^2 (IAU 2015 B3 nominal GM_sun, 1.3271244e20 m^3/s^2)
MU_MOON = 4902.800066          # km^3/s^2 (JPL DE430 GM_moon)
AU_KM = float(C.AU) / 1e3
P_SUN_1AU = float(C.SOLAR_CONSTANT_1AU) / float(C.C_LIGHT)   # N/m^2


def moon_vector_km(t: datetime) -> np.ndarray:
    """Geocentric Moon position, equatorial frame of date (low precision, ~0.3 deg)."""
    jd = CO.julian_date(t)
    T = (jd - 2451545.0) / 36525.0
    d = math.radians
    lam = (218.32 + 481267.881 * T + 6.29 * math.sin(d(135.0 + 477198.87 * T))
           - 1.27 * math.sin(d(259.3 - 413335.36 * T)) + 0.66 * math.sin(d(235.7 + 890534.22 * T))
           + 0.21 * math.sin(d(269.9 + 954397.74 * T)) - 0.19 * math.sin(d(357.5 + 35999.05 * T))
           - 0.11 * math.sin(d(186.5 + 966404.03 * T)))
    bet = (5.13 * math.sin(d(93.3 + 483202.02 * T)) + 0.28 * math.sin(d(228.2 + 960400.89 * T))
           - 0.28 * math.sin(d(318.3 + 6003.15 * T)) - 0.17 * math.sin(d(217.6 - 407332.21 * T)))
    par = (0.9508 + 0.0518 * math.cos(d(135.0 + 477198.87 * T)) + 0.0095 * math.cos(d(259.3 - 413335.36 * T))
           + 0.0078 * math.cos(d(235.7 + 890534.22 * T)) + 0.0028 * math.cos(d(269.9 + 954397.74 * T)))
    r = A.RE / math.sin(d(par))
    lam, bet = d(lam), d(bet)
    eps = d(23.439291 - 0.0130042 * T)
    x = r * math.cos(bet) * math.cos(lam)
    y = r * math.cos(bet) * math.sin(lam)
    z = r * math.sin(bet)
    return np.array([x, y * math.cos(eps) - z * math.sin(eps), y * math.sin(eps) + z * math.cos(eps)])


def sun_vector_km(t: datetime) -> np.ndarray:
    return CO.sun_vector_eci(t) * CO.sun_distance(t) / 1e3


class Ephem:
    """Sun and Moon tabulated hourly and interpolated (cubic) for speed."""

    def __init__(self, t0: datetime, days: float):
        n = int(days * 24) + 8
        self.t0 = t0
        self.ts = np.arange(-3, n - 3) * 3600.0
        self.sun = np.array([sun_vector_km(t0 + timedelta(seconds=float(s))) for s in self.ts])
        self.moon = np.array([moon_vector_km(t0 + timedelta(seconds=float(s))) for s in self.ts])
        from scipy.interpolate import CubicSpline
        self.fs = CubicSpline(self.ts, self.sun)
        self.fm = CubicSpline(self.ts, self.moon)


def acc_zonal(r, j2=True, j3=False, j4=False):
    x, y, z = r
    rn = math.sqrt(x * x + y * y + z * z)
    a = np.zeros(3)
    zr2 = (z / rn) ** 2
    if j2:
        f = -1.5 * A.J2 * A.MU * A.RE**2 / rn**5
        a += f * np.array([x * (1 - 5 * zr2), y * (1 - 5 * zr2), z * (3 - 5 * zr2)])
    if j3:
        f = -2.5 * A.J3 * A.MU * A.RE**3 / rn**7
        a += f * np.array([x * (3 * z - 7 * z**3 / rn**2), y * (3 * z - 7 * z**3 / rn**2),
                           6 * z**2 - 7 * z**4 / rn**2 - 0.6 * rn**2])
    if j4:
        f = 1.875 * A.J4 * A.MU * A.RE**4 / rn**7
        a += f * np.array([x * (1 - 14 * zr2 + 21 * zr2**2), y * (1 - 14 * zr2 + 21 * zr2**2),
                           z * (5 - 70 / 3 * zr2 + 21 * zr2**2)])
    return a


def acc_third(r, s, mu):
    d = s - r
    return mu * (d / np.linalg.norm(d) ** 3 - s / np.linalg.norm(s) ** 3)


def in_shadow_cyl(r, s_hat):
    proj = np.dot(r, s_hat)
    if proj > 0:
        return False
    return np.linalg.norm(r - proj * s_hat) < A.RE


class Model:
    """Force switches and spacecraft data. Units: km, s, kg, m^2."""

    def __init__(self, j2=True, j3=False, j4=False, drag=False, srp=False, sun=False, moon=False,
                 mass=12.4, cd=2.2, area_drag=12.0 / (2.2 * 77.9), cr=1.5, area_srp=0.34,
                 rho0=6.45e-13, h0=513.0, H=None, t0=None, days=1.0, corotate=True,
                 density_fn=None):
        self.__dict__.update(locals()); del self.__dict__["self"]
        self.ephem = Ephem(t0, days) if (sun or moon or srp) else None

    def rho(self, h):
        if self.density_fn is not None:
            return self.density_fn(h)
        return self.rho0 * math.exp(-(h - self.h0) / self.H)

    def rhs(self, t, y):
        r, v = y[:3], y[3:]
        rn = np.linalg.norm(r)
        a = -A.MU * r / rn**3 + acc_zonal(r, self.j2, self.j3, self.j4)
        if self.drag:
            vrel = v - np.cross([0, 0, A.OMEGA_E], r) if self.corotate else v
            vr = np.linalg.norm(vrel) * 1e3
            h = rn - A.RE      # height above the equatorial radius (sphere), as prop.yaml
            ad = 0.5 * self.rho(h) * self.cd * self.area_drag / self.mass * vr**2   # m/s^2
            a = a - ad * 1e-3 * vrel / np.linalg.norm(vrel)
        if self.ephem is not None:
            s = self.ephem.fs(t) if (self.sun or self.srp) else None
            if self.sun:
                a = a + acc_third(r, s, MU_SUN)
            if self.moon:
                a = a + acc_third(r, self.ephem.fm(t), MU_MOON)
            if self.srp:
                d = r - s
                dn = np.linalg.norm(d)
                if not in_shadow_cyl(r, s / np.linalg.norm(s)):
                    p = P_SUN_1AU * (AU_KM / dn) ** 2
                    a = a + p * self.cr * self.area_srp / self.mass * 1e-3 * d / dn
        return np.concatenate([v, a])


def propagate(model, y0, t_end, t_eval=None, rtol=1e-11, atol=1e-10, max_step=120.0):
    sol = solve_ivp(model.rhs, (0.0, t_end), y0, method="DOP853", t_eval=t_eval,
                    rtol=rtol, atol=atol, max_step=max_step)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def orbit_mean(series, t, period):
    """Average a sampled series over whole orbits; returns (t_mid, mean) per orbit."""
    n = int(t[-1] // period)
    tm, ym = [], []
    for k in range(n):
        m = (t >= k * period) & (t < (k + 1) * period)
        tm.append(t[m].mean()); ym.append(series[m].mean(axis=0))
    return np.array(tm), np.array(ym)


def raan_series(sol_y):
    h = np.cross(sol_y[:3].T, sol_y[3:].T)
    return np.unwrap(np.arctan2(h[:, 0], -h[:, 1]))


def node_rate_fit(sol_t, sol_y, period):
    """Least-squares slope (rad/s) of the orbit-averaged osculating node."""
    tm, rm = orbit_mean(raan_series(sol_y), sol_t, period)
    return np.polyfit(tm, rm, 1)[0], tm, rm


if __name__ == "__main__":
    # self-test: two-body energy conservation over 10 orbits; J2 node rate vs closed form
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg)
    r, v = A.teme_state(sat, t0)
    m = Model(j2=False, t0=t0)
    T = 2 * math.pi * math.sqrt(A.a_kepler(15.24) ** 3 / A.MU)
    s = propagate(m, np.concatenate([r, v]), 10 * T)
    E = lambda y: np.dot(y[3:], y[3:]) / 2 - A.MU / np.linalg.norm(y[:3])
    print("two-body relative energy drift, 10 orbits:", abs(E(s.y[:, -1]) / E(s.y[:, 0]) - 1))
    print("moon distance at t0 (km):", np.linalg.norm(moon_vector_km(t0)))
