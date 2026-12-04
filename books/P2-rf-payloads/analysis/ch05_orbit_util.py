#!/usr/bin/env python3
"""Shared orbit helpers for the Chapter 5-8 scripts of P2 (SGP4 from the EOSAT-1 TLE).

Propagates sim/configs/eosat1/orbit.yaml's TLE with the sgp4 package (WGS-72, as the
simulator's OrbitPropagator does), rotates TEME to Earth-fixed with GMST (polar motion
and the equation of the equinoxes neglected: < 30 m at LEO, far below anything used
here), and computes look angles from geodetic sites on WGS-84.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

A_WGS84 = 6378.137
F_WGS84 = 1 / 298.257223563
E2_WGS84 = F_WGS84 * (2 - F_WGS84)
OMEGA_E = 7.2921150e-5  # rad/s
C_KM_S = 299_792.458


def load_yaml(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


ORBIT = load_yaml("orbit.yaml")
SAT = Satrec.twoline2rv(ORBIT["tle_line1"], ORBIT["tle_line2"])
T0 = datetime.fromisoformat(ORBIT["t0_epoch"].replace("Z", "+00:00"))


def gmst_rad(jd_ut1: np.ndarray) -> np.ndarray:
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = 67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t**2 - 6.2e-6 * t**3
    return np.radians((g % 86400) / 240.0)


def propagate(t_s: np.ndarray, start: datetime = T0):
    """Return (r_ecef km, v_ecef km/s) arrays of shape (n,3) at t_s seconds after start."""
    jd0, fr0 = jday(start.year, start.month, start.day, start.hour, start.minute,
                    start.second + start.microsecond * 1e-6)
    fr = fr0 + np.asarray(t_s) / 86400.0
    jd = np.full_like(fr, jd0)
    err, r, v = SAT.sgp4_array(jd, fr)
    if np.any(err):
        raise RuntimeError("sgp4 error")
    th = gmst_rad(jd + fr)
    c, s = np.cos(th), np.sin(th)
    rx = c * r[:, 0] + s * r[:, 1]
    ry = -s * r[:, 0] + c * r[:, 1]
    vx = c * v[:, 0] + s * v[:, 1] + OMEGA_E * ry
    vy = -s * v[:, 0] + c * v[:, 1] - OMEGA_E * rx
    return np.stack([rx, ry, r[:, 2]], 1), np.stack([vx, vy, v[:, 2]], 1)


def site_ecef(lat_deg: float, lon_deg: float, alt_km: float = 0.0) -> np.ndarray:
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    n = A_WGS84 / math.sqrt(1 - E2_WGS84 * math.sin(la) ** 2)
    return np.array([(n + alt_km) * math.cos(la) * math.cos(lo),
                     (n + alt_km) * math.cos(la) * math.sin(lo),
                     (n * (1 - E2_WGS84) + alt_km) * math.sin(la)])


def up_vector(lat_deg: float, lon_deg: float) -> np.ndarray:
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])


def elevation_deg(r: np.ndarray, site: np.ndarray, up: np.ndarray) -> np.ndarray:
    d = r - site
    return np.degrees(np.arcsin((d @ up) / np.linalg.norm(d, axis=1)))


def passes(t: np.ndarray, el: np.ndarray, mask: float):
    """List of (t_start, t_end, max_el) for contiguous runs of el >= mask."""
    vis = el >= mask
    out, i, n = [], 0, len(t)
    while i < n:
        if vis[i]:
            j = i
            while j + 1 < n and vis[j + 1]:
                j += 1
            out.append((t[i], t[j], float(el[i:j + 1].max())))
            i = j + 1
        else:
            i += 1
    return out


def subpoint(r: np.ndarray):
    lon = np.degrees(np.arctan2(r[:, 1], r[:, 0]))
    lat = np.degrees(np.arctan2(r[:, 2], np.hypot(r[:, 0], r[:, 1])))  # geocentric
    return lat, lon
