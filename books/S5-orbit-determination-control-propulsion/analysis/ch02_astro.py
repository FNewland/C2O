#!/usr/bin/env python3
"""S5 Ch 2 library: elements, frames and time used by the Ch 1-4 scripts.

Pure numpy + sgp4 + pyyaml; constants from tools/c2o_core (WGS-84 / EGM96).
Functions:
  load_cfg()                 EOSAT-1 orbit.yaml, prop.yaml, geometry.yaml
  satrec(cfg)                sgp4 Satrec from the canonical TLE (WGS-72, as the sim)
  teme_state(sat, t)         TEME position/velocity (km, km/s) at a UTC datetime
  gmst82(jd_ut1)             IAU-1982 GMST (rad), the angle SGP4's TEME uses
  teme_to_ecef(r, v, t)      TEME -> pseudo-Earth-fixed (polar motion neglected)
  ecef_to_geodetic(r)        WGS-84 geodetic lat, lon (rad), h (km) - iterative
  rv2coe / coe2rv            classical elements <-> Cartesian
  rv2equinoctial             non-singular (a, h, k, p, q, lambda) set
Run as a script to print a self-test.
"""
from __future__ import annotations

import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday, WGS72

HERE = Path(__file__).resolve()
VOL = HERE.parents[1]
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import constants as C  # noqa: E402

MU = float(C.MU_EARTH) / 1e9          # km^3/s^2
RE = float(C.R_EARTH_EQ) / 1e3        # km
F = float(C.F_EARTH)
E2 = F * (2 - F)
J2, J3, J4 = float(C.J2), float(C.J3), float(C.J4)
OMEGA_E = float(C.OMEGA_EARTH)        # rad/s
SUN_RATE = float(C.SSO_NODE_RATE)     # rad/s, 360 deg per tropical year
R_SPHERE_SIM = 6371.0                 # km, orbit.yaml earth_radius_km (sim's spherical LLA)


def load_cfg():
    rd = lambda p: yaml.safe_load((CFG / p).read_text(encoding="utf-8"))
    return {"orbit": rd("orbit.yaml"), "prop": rd("subsystems/prop.yaml"),
            "geometry": rd("geometry.yaml"), "aocs": rd("subsystems/aocs.yaml")}


def tle_fields(cfg):
    l2 = cfg["orbit"]["tle_line2"]
    return {"inc_deg": float(l2[8:16]), "raan_deg": float(l2[17:25]),
            "ecc": float("0." + l2[26:33].strip()), "argp_deg": float(l2[34:42]),
            "M_deg": float(l2[43:51]), "n_rev_day": float(l2[52:63])}


def satrec(cfg):
    o = cfg["orbit"]
    return Satrec.twoline2rv(o["tle_line1"], o["tle_line2"], WGS72)


def epoch(cfg) -> datetime:
    return datetime.fromisoformat(cfg["orbit"]["t0_epoch"].replace("Z", "+00:00"))


def jd_of(t: datetime):
    s = t.second + t.microsecond * 1e-6
    return jday(t.year, t.month, t.day, t.hour, t.minute, s)


def teme_state(sat, t: datetime):
    jd, fr = jd_of(t)
    err, r, v = sat.sgp4(jd, fr)
    if err:
        raise RuntimeError(f"sgp4 error {err}")
    return np.array(r), np.array(v)


def gmst82(jd_ut1: float) -> float:
    """IAU-1982 GMST (rad). UT1 taken equal to UTC here (|UT1-UTC| < 0.9 s)."""
    tut1 = (jd_ut1 - 2451545.0) / 36525.0
    g = (67310.54841 + (876600.0 * 3600 + 8640184.812866) * tut1
         + 0.093104 * tut1**2 - 6.2e-6 * tut1**3)
    return math.radians((g % 86400.0) / 240.0) % (2 * math.pi)


def rot3(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])


def teme_to_ecef(r, v, t: datetime):
    jd, fr = jd_of(t)
    th = gmst82(jd + fr)
    R = rot3(th)
    w = np.array([0, 0, OMEGA_E])
    r_e = R @ r
    v_e = R @ v - np.cross(w, r_e)
    return r_e, v_e


def ecef_to_geodetic(r, a_eq=None):
    """Geodetic latitude, longitude (rad) and height (km) on an ellipsoid with WGS-84
    flattening and equatorial radius a_eq (default WGS-84 6378.137 km), iterative."""
    RE_ = RE if a_eq is None else a_eq
    x, y, z = r
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - E2))
    for _ in range(10):
        N = RE_ / math.sqrt(1 - E2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - N
        lat_new = math.atan2(z, p * (1 - E2 * N / (N + h)))
        if abs(lat_new - lat) < 1e-13:
            lat = lat_new
            break
        lat = lat_new
    N = RE_ / math.sqrt(1 - E2 * math.sin(lat) ** 2)
    h = p / math.cos(lat) - N
    return lat, lon, h


def ecef_to_spherical(r, radius=R_SPHERE_SIM):
    """Height above a true sphere of the given radius (geocentric latitude)."""
    rn = np.linalg.norm(r)
    return math.asin(r[2] / rn), math.atan2(r[1], r[0]), rn - radius


def ecef_to_sim_lla(r):
    """The simulator's convention (smo_common _eci_to_lla, re-implemented from its
    description): geodetic height on an ellipsoid with WGS-84 flattening but a
    6371 km equatorial radius (orbit.yaml earth_radius_km)."""
    return ecef_to_geodetic(r, a_eq=R_SPHERE_SIM)


def rv2coe(r, v, mu=MU):
    r = np.asarray(r, float); v = np.asarray(v, float)
    rn, vn = np.linalg.norm(r), np.linalg.norm(v)
    h = np.cross(r, v); hn = np.linalg.norm(h)
    nvec = np.cross([0, 0, 1.0], h); nn = np.linalg.norm(nvec)
    evec = ((vn**2 - mu / rn) * r - np.dot(r, v) * v) / mu
    e = np.linalg.norm(evec)
    a = 1.0 / (2.0 / rn - vn**2 / mu)
    i = math.acos(h[2] / hn)
    raan = math.atan2(h[0], -h[1]) % (2 * math.pi)
    argp = math.atan2(np.dot(np.cross(nvec, evec), h) / hn, np.dot(nvec, evec)) % (2 * math.pi) if e > 1e-12 else 0.0
    nu = math.atan2(np.dot(np.cross(evec, r), h) / hn, np.dot(evec, r)) % (2 * math.pi) if e > 1e-12 else 0.0
    u = math.atan2(np.dot(np.cross(nvec, r), h) / hn, np.dot(nvec, r)) % (2 * math.pi)
    E = 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu / 2), math.sqrt(1 + e) * math.cos(nu / 2))
    M = (E - e * math.sin(E)) % (2 * math.pi)
    return {"a": a, "e": e, "i": i, "raan": raan, "argp": argp, "nu": nu, "M": M, "u": u,
            "ex": evec, "h": h}


def kepler_E(M, e, tol=1e-14):
    E = M if e < 0.8 else math.pi
    for _ in range(50):
        d = (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
        E -= d
        if abs(d) < tol:
            break
    return E


def coe2rv(a, e, i, raan, argp, M, mu=MU):
    E = kepler_E(M, e)
    nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))
    p = a * (1 - e * e)
    rn = p / (1 + e * math.cos(nu))
    r_pf = np.array([rn * math.cos(nu), rn * math.sin(nu), 0])
    v_pf = math.sqrt(mu / p) * np.array([-math.sin(nu), e + math.cos(nu), 0])
    Q = (rot3(-raan) @ np.array([[1, 0, 0], [0, math.cos(-i), math.sin(-i)],
                                 [0, -math.sin(-i), math.cos(-i)]]) @ rot3(-argp))
    return Q @ r_pf, Q @ v_pf


def rv2equinoctial(r, v, mu=MU):
    c = rv2coe(r, v, mu)
    w = c["argp"] + c["raan"]
    return {"a": c["a"], "h": c["e"] * math.sin(w), "k": c["e"] * math.cos(w),
            "p": math.tan(c["i"] / 2) * math.sin(c["raan"]),
            "q": math.tan(c["i"] / 2) * math.cos(c["raan"]),
            "lambda": (c["M"] + w) % (2 * math.pi)}


def a_kepler(n_rev_day, mu=MU):
    n = n_rev_day * 2 * math.pi / 86400.0
    return (mu / n**2) ** (1 / 3)


if __name__ == "__main__":
    cfg = load_cfg()
    sat = satrec(cfg)
    t0 = epoch(cfg)
    r, v = teme_state(sat, t0)
    c = rv2coe(r, v)
    r2, v2 = coe2rv(c["a"], c["e"], c["i"], c["raan"], c["argp"], c["M"])
    print("round trip |dr| km:", np.linalg.norm(r2 - r), " |dv| km/s:", np.linalg.norm(v2 - v))
    print("Brouwer a (sgp4 no_kozai):", sat.a * sat.radiusearthkm, "km")
