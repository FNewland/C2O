#!/usr/bin/env python3
"""Shared helpers for D3 Chapters 13-16 (geomagnetic field, drag, MMOD, operations).

Contents
  * constants (WGS-84, as D1 Part V and analysis/00_baseline_check.py)
  * read the EOSAT-1 configuration (read-only)
  * SGP4 track of the EOSAT-1 TLE with WGS-84 geodetic coordinates
  * IGRF-14 spherical-harmonic synthesis to degree 13 (own implementation,
    coefficients in ch13_igrf14_coeffs.py), with the field returned in ECEF
  * the simulator's tilted dipole (smo_common/attitude.py constants, re-coded)
  * the NOMINAL body frame (+X ~ velocity, +Y orbit normal, +Z zenith)
  * readers for the GFZ Kp/ap/F10.7 file and the SWPC Cycle 25 prediction
    cached in analysis/data/ by the Chapter 1 scripts

Nothing here imports simulator code (GPL); the configs are read as YAML data.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

from ch13_igrf14_coeffs import IGRF14_2025

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
DATA = HERE / "data"

MU = 398600.4418            # km^3/s^2
RE = 6378.137               # km, WGS-84 equatorial radius
F_WGS84 = 1.0 / 298.257223563
RE_IGRF = 6371.2            # km, IGRF reference radius
OMEGA_E = 7.2921150e-5      # rad/s
YEAR_S = 365.25 * 86400.0
DEG = math.pi / 180.0

# Simulator tilted dipole, smo_common/attitude.py (read 2026-12-01)
SIM_B0_T = 3.12e-5          # B0_SURF
SIM_R_M = 6378137.0         # R_EARTH used with B0_SURF
SIM_COLAT_DEG = 9.41
SIM_ELONG_DEG = -72.7


def load_yaml(p: Path):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def cfg(name: str):
    return load_yaml(CFG / name)


# ------------------------------------------------------------------ time
def jday(t: datetime):
    from sgp4.api import jday as _jd
    return _jd(t.year, t.month, t.day, t.hour, t.minute, t.second + t.microsecond * 1e-6)


def gmst_rad(jd_ut1: float) -> float:
    tt = (jd_ut1 - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * tt
         + 0.093104 * tt * tt - 6.2e-6 * tt ** 3)
    return math.radians((g % 86400.0) / 240.0)


def decimal_year(t: datetime) -> float:
    y0 = datetime(t.year, 1, 1, tzinfo=timezone.utc)
    y1 = datetime(t.year + 1, 1, 1, tzinfo=timezone.utc)
    return t.year + (t - y0).total_seconds() / (y1 - y0).total_seconds()


# ------------------------------------------------------------------ geodesy
def ecef_to_geodetic(x, y, z):
    e2 = F_WGS84 * (2 - F_WGS84)
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - e2))
    for _ in range(8):
        N = RE / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - N
        lat = math.atan2(z, p * (1 - e2 * N / (N + h)))
    N = RE / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    h = p / math.cos(lat) - N
    return math.degrees(lat), math.degrees(lon), h


def geodetic_to_ecef(lat_deg, lon_deg, h_km):
    e2 = F_WGS84 * (2 - F_WGS84)
    la, lo = lat_deg * DEG, lon_deg * DEG
    N = RE / math.sqrt(1 - e2 * math.sin(la) ** 2)
    return np.array([(N + h_km) * math.cos(la) * math.cos(lo),
                     (N + h_km) * math.cos(la) * math.sin(lo),
                     (N * (1 - e2) + h_km) * math.sin(la)])


def eci_to_ecef(r, g):
    c, s = math.cos(g), math.sin(g)
    return np.array([c * r[0] + s * r[1], -s * r[0] + c * r[1], r[2]])


def ecef_to_eci(r, g):
    c, s = math.cos(g), math.sin(g)
    return np.array([c * r[0] - s * r[1], s * r[0] + c * r[1], r[2]])


# ------------------------------------------------------------------ orbit
def tle_lines():
    o = cfg("orbit.yaml")
    return o["tle_line1"], o["tle_line2"], o["t0_epoch"]


def track(hours=24.0, step_s=30.0, start: datetime | None = None):
    """SGP4 track of the EOSAT-1 TLE. Returns a list of dicts."""
    from sgp4.api import Satrec
    l1, l2, t0s = tle_lines()
    sat = Satrec.twoline2rv(l1, l2)
    t0 = start or datetime.fromisoformat(t0s.replace("Z", "+00:00"))
    out = []
    for k in range(int(round(hours * 3600 / step_s))):
        t = t0 + timedelta(seconds=k * step_s)
        jd, fr = jday(t)
        e, r, v = sat.sgp4(jd, fr)
        if e:
            raise RuntimeError(f"SGP4 error {e}")
        g = gmst_rad(jd + fr)
        r = np.array(r); v = np.array(v)
        re_ = eci_to_ecef(r, g)
        lat, lon, h = ecef_to_geodetic(*re_)
        vrel = v - np.cross([0.0, 0.0, OMEGA_E], r)
        out.append(dict(t=t, r=r, v=v, g=g, r_ecef=re_, lat=lat, lon=lon, h=h,
                        vrel=float(np.linalg.norm(vrel)), vrel_vec=vrel))
    return out


def body_frame(r, v):
    """NOMINAL body axes in ECI (rows x, y, z): +Z zenith, +Y orbit normal, +X = Y x Z."""
    z = r / np.linalg.norm(r)
    y = np.cross(r, v); y /= np.linalg.norm(y)
    x = np.cross(y, z)
    return np.vstack([x, y, z])


# ------------------------------------------------------------------ IGRF-14
def _coeff_arrays(year: float, nmax: int = 13):
    g = np.zeros((nmax + 1, nmax + 1)); h = np.zeros((nmax + 1, nmax + 1))
    dt = year - 2025.0
    for gh, n, m, val, sv in IGRF14_2025:
        if n > nmax:
            continue
        if gh == "g":
            g[n, m] = val + sv * dt
        else:
            h[n, m] = val + sv * dt
    return g, h


def _schmidt(nmax, theta):
    """Schmidt semi-normalised P_n^m(cos theta) and dP/dtheta (no Condon-Shortley phase).

    Gauss-normalised recursion (as in the IGRF reference programs), then the
    Schmidt factors S[n, m]."""
    c, s = math.cos(theta), math.sin(theta)
    P = np.zeros((nmax + 1, nmax + 1)); dP = np.zeros_like(P)
    P[0, 0] = 1.0
    for n in range(1, nmax + 1):
        for m in range(0, n + 1):
            if m == n:
                P[n, n] = s * P[n - 1, n - 1]
                dP[n, n] = s * dP[n - 1, n - 1] + c * P[n - 1, n - 1]
            else:
                K = ((n - 1) ** 2 - m ** 2) / ((2 * n - 1) * (2 * n - 3)) if n > 1 else 0.0
                p2 = P[n - 2, m] if n >= 2 else 0.0
                d2 = dP[n - 2, m] if n >= 2 else 0.0
                P[n, m] = c * P[n - 1, m] - K * p2
                dP[n, m] = c * dP[n - 1, m] - s * P[n - 1, m] - K * d2
    S = np.zeros_like(P); S[0, 0] = 1.0
    for n in range(1, nmax + 1):
        S[n, 0] = S[n - 1, 0] * (2 * n - 1) / n
        for m in range(1, n + 1):
            f = 2.0 if m == 1 else 1.0
            S[n, m] = S[n, m - 1] * math.sqrt((n - m + 1) * f / (n + m))
    return P * S, dP * S


def igrf_ecef(r_ecef_km, year: float, nmax: int = 13) -> np.ndarray:
    """IGRF-14 main field (nT) as an ECEF vector at an ECEF position (km)."""
    x, y, z = r_ecef_km
    r = math.sqrt(x * x + y * y + z * z)
    theta = math.acos(z / r)
    phi = math.atan2(y, x)
    g, h = _coeff_arrays(year, nmax)
    P, dP = _schmidt(nmax, theta)
    st = max(math.sin(theta), 1e-12)
    Br = Bt = Bp = 0.0
    for n in range(1, nmax + 1):
        ar = (RE_IGRF / r) ** (n + 2)
        for m in range(0, n + 1):
            cm, sm = math.cos(m * phi), math.sin(m * phi)
            gh = g[n, m] * cm + h[n, m] * sm
            Br += (n + 1) * ar * gh * P[n, m]
            Bt += -ar * gh * dP[n, m]
            Bp += ar * m * (g[n, m] * sm - h[n, m] * cm) * P[n, m] / st
    # spherical (r, theta, phi) -> ECEF
    ct, cp, sp = math.cos(theta), math.cos(phi), math.sin(phi)
    er = np.array([st * cp, st * sp, ct])
    et = np.array([ct * cp, ct * sp, -st])
    ep = np.array([-sp, cp, 0.0])
    return Br * er + Bt * et + Bp * ep


def igrf_potential(r_ecef_km, year: float, nmax: int = 13) -> float:
    """Scalar potential V (nT km) with B = -grad V; used only as an independent check."""
    x, y, z = r_ecef_km
    r = math.sqrt(x * x + y * y + z * z)
    theta = math.acos(z / r); phi = math.atan2(y, x)
    g, h = _coeff_arrays(year, nmax)
    P, _ = _schmidt(nmax, theta)
    V = 0.0
    for n in range(1, nmax + 1):
        ar = (RE_IGRF / r) ** (n + 1)
        for m in range(0, n + 1):
            V += RE_IGRF * ar * (g[n, m] * math.cos(m * phi) + h[n, m] * math.sin(m * phi)) * P[n, m]
    return V


def igrf_dipole(year: float):
    g, h = _coeff_arrays(year, 1)
    g10, g11, h11 = g[1, 0], g[1, 1], h[1, 1]
    B0 = math.sqrt(g10 ** 2 + g11 ** 2 + h11 ** 2)      # nT at RE_IGRF
    colat = math.degrees(math.acos(-g10 / B0))           # north geomagnetic pole
    lon = math.degrees(math.atan2(-h11, -g11))
    return {"g10": g10, "g11": g11, "h11": h11, "B0_nT": B0,
            "pole_colat_deg": colat, "pole_lon_deg": lon}


def sim_dipole_ecef(r_ecef_km) -> np.ndarray:
    """The simulator's field (nT), re-coded from smo_common.attitude.igrf_dipole_eci in ECEF."""
    colat, elong = SIM_COLAT_DEG * DEG, SIM_ELONG_DEG * DEG
    m_hat = np.array([math.sin(colat) * math.cos(elong),
                      math.sin(colat) * math.sin(elong), math.cos(colat)])
    r = np.linalg.norm(r_ecef_km) * 1e3
    rh = np.asarray(r_ecef_km) / np.linalg.norm(r_ecef_km)
    coef = SIM_B0_T * (SIM_R_M / r) ** 3
    return 1e9 * coef * (3.0 * float(np.dot(m_hat, rh)) * rh - m_hat)


# ------------------------------------------------------------------ space-weather data
def load_gfz():
    """GFZ Kp/ap/Ap/SN/F10.7 file (CC BY 4.0) cached by the Chapter 1 scripts."""
    p = DATA / "gfz_Kp_ap_Ap_SN_F107_since_1932.txt"
    rows = []
    for ln in p.read_text().splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        q = ln.split()
        y, mo, d = int(q[0]), int(q[1]), int(q[2])
        kp = [float(x) for x in q[7:15]]
        ap = [int(x) for x in q[15:23]]
        rows.append(dict(date=datetime(y, mo, d, tzinfo=timezone.utc), kp=kp, ap=ap,
                         Ap=int(q[23]), SN=int(q[24]), f107obs=float(q[25]),
                         f107adj=float(q[26])))
    return rows


def load_swpc_pred():
    p = DATA / "swpc_predicted_solar_cycle.json"
    return json.loads(p.read_text())


def write_json(obj, path: Path):
    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, datetime):
            return o.isoformat()
        raise TypeError(type(o))
    path.write_text(json.dumps(obj, indent=2, default=conv), encoding="utf-8")
