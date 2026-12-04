#!/usr/bin/env python3
"""Shared orbit, Sun and field helpers for the S4 Chapter 5-8 scripts.

Not a result script on its own: `python3 ch05_env.py` prints a self-check
(beta angle at the configured epoch against the O1 yearly range, eclipse
fraction against O1, field magnitude against H5).

Models (all deliberately simple and stated in the chapters):
  * circular orbit at r = R_E + 513 km, i = 97.39 deg, RAAN and argument of
    latitude from the configured TLE (orbit.yaml), RAAN advanced at the
    sun-synchronous rate 0.9856 deg/day;
  * low-precision solar ephemeris (mean longitude / mean anomaly series,
    accuracy about 0.01 deg, ample for attitude geometry);
  * GMST from the Julian date (IAU 1982 linear term);
  * the simulator's own tilted-dipole field, imported from smo_common so the
    chapters' numbers are those the simulator uses;
  * cylindrical Earth shadow.
Dependencies: numpy, PyYAML; smo_common from sim/packages (read-only import).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-simulator" / "src"))

from smo_common import attitude as att  # noqa: E402

MU = att.MU_EARTH
RE = att.R_EARTH
DEG = math.pi / 180.0
ARCSEC = DEG / 3600.0


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


ORBIT = load("orbit.yaml")
AOCS = load("subsystems/aocs.yaml")
GEOM = load("geometry.yaml")

H_KM = float(ORBIT["altitude_km"])
R_ORB = RE + H_KM * 1e3
INC = float(ORBIT["inclination_deg"]) * DEG
_l2 = ORBIT["tle_line2"].split()
RAAN0 = float(_l2[3]) * DEG
U0 = (float(_l2[5]) + float(_l2[6])) * DEG          # argp + mean anomaly
N_REV_DAY = float(_l2[7])
PERIOD = 86400.0 / N_REV_DAY                        # s (TLE value, 94.49 min)
N_ORB = 2 * math.pi / PERIOD                        # rad/s, used for phase
JD0 = 2461273.0                                     # 2026-08-20T12:00:00Z
RAAN_RATE = 0.9856473 * DEG / 86400.0               # sun-synchronous


def sun_eci(jd: float) -> np.ndarray:
    """Unit Sun vector, mean equator and equinox of date (low precision)."""
    n = jd - 2451545.0
    L = (280.460 + 0.9856474 * n) % 360.0
    g = ((357.528 + 0.9856003 * n) % 360.0) * DEG
    lam = (L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) * DEG
    eps = (23.439 - 0.0000004 * n) * DEG
    return np.array([math.cos(lam), math.cos(eps) * math.sin(lam),
                     math.sin(eps) * math.sin(lam)])


def gmst(jd: float) -> float:
    d = jd - 2451545.0
    return ((280.46061837 + 360.98564736629 * d) % 360.0) * DEG


def orbit_state(t: float, jd0: float = JD0, raan0: float = RAAN0,
                u0: float = U0):
    """r (m), v (m/s), orbit normal (unit) at t seconds after jd0."""
    raan = raan0 + RAAN_RATE * t
    u = u0 + N_ORB * t
    cO, sO, ci, si = math.cos(raan), math.sin(raan), math.cos(INC), math.sin(INC)
    p_hat = np.array([cO, sO, 0.0])                       # node line
    q_hat = np.array([-sO * ci, cO * ci, si])             # 90 deg along orbit
    r_hat = math.cos(u) * p_hat + math.sin(u) * q_hat
    t_hat = -math.sin(u) * p_hat + math.cos(u) * q_hat
    v = math.sqrt(MU / R_ORB)
    h_hat = np.cross(p_hat, q_hat)
    return R_ORB * r_hat, v * t_hat, h_hat


def env(t: float, jd0: float = JD0):
    """Environment dict at t s after jd0: r, v, sun, B (T, ECI), eclipse, beta."""
    r, v, h = orbit_state(t, jd0)
    jd = jd0 + t / 86400.0
    s = sun_eci(jd)
    B = att.igrf_dipole_eci(r, gmst(jd))
    rh = r / np.linalg.norm(r)
    proj = float(np.dot(r, s))
    perp = np.linalg.norm(r - proj * s)
    ecl = proj < 0 and perp < RE
    beta = math.asin(float(np.dot(s, h)))
    return {"r": r, "v": v, "sun": s, "B": B, "eclipse": ecl,
            "beta": beta, "nadir": -rh, "h": h, "jd": jd}


def nadir_dcm(r, v):
    """EOSAT-1 nominal attitude DCM (ECI -> body): BODY_FROM_LVLH = diag(1,-1,-1)
    applied to smo_common.attitude.lvlh_dcm (aocs_basic.nominal_body_dcm)."""
    return np.diag([1.0, -1.0, -1.0]) @ att.lvlh_dcm(r, v)


def sun_dcm(s, r):
    return att.sun_frame_dcm(s, r)


if __name__ == "__main__":
    e0 = env(0.0)
    print(f"beta at t0 (2026-08-20 12:00 UTC) = {e0['beta']/DEG:.2f} deg")
    # beta over a year at 1-day steps (RAAN advances at the SSO rate)
    betas = [env(d * 86400.0)["beta"] / DEG for d in range(366)]
    print(f"beta over a year: {min(betas):.2f} .. {max(betas):.2f} deg "
          "(O1 NUMBER_LOG: -31.2 .. -20.8)")
    ts = np.arange(0, PERIOD, 5.0)
    ecl = np.mean([env(t)["eclipse"] for t in ts])
    print(f"eclipse fraction, first orbit = {ecl:.3f} (O1: 0.351-0.372)")
    Bm = [np.linalg.norm(env(t)["B"]) * 1e6 for t in np.arange(0, 86400, 30)]
    print(f"|B| over one day: {min(Bm):.1f} .. {max(Bm):.1f} uT "
          "(dipole bounds 24.7 .. 49.5 uT at 513 km)")
    C = nadir_dcm(e0["r"], e0["v"])
    print("nadir body -Z in ECI . nadir =",
          round(float(np.dot(C.T @ np.array([0, 0, -1.0]), e0["nadir"])), 12))
