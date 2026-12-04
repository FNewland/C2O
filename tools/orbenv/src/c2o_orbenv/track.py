"""SGP4 track with WGS-84 geodetic coordinates, the air-relative velocity and the body frame.

The method is the one of books/D3 ``analysis/00_baseline_check.py`` and
``ch13_orbitlib.py`` (written again here, MIT): SGP4 (``sgp4``, MIT) from the
TLE, TEME taken as inertial, Earth rotation by GMST (IAU 1982 expression),
iterative geodetic latitude and height on the WGS-84 ellipsoid, and the velocity
of the spacecraft relative to an atmosphere that co-rotates with the Earth,
``v_rel = v - omega x r``.

Body frame of the NOMINAL attitude (``geometry.yaml``): +Z zenith (r hat), +Y the
orbit angular momentum, +X = Y x Z (along track, close to the velocity).

All quantities are SI (m, m/s, rad) except latitude/longitude, kept in degrees
because the density models take degrees.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import numpy as np

from ._core import constants as C

RE = float(C.R_EARTH_EQ)
F_WGS84 = float(C.F_EARTH)
OMEGA_E = float(C.OMEGA_EARTH)


def gmst_rad(jd_ut1: float) -> float:
    """Greenwich mean sidereal time (IAU 1982, Aoki et al.), radians."""
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t - 6.2e-6 * t ** 3)
    return math.radians((g % 86400.0) / 240.0)


def ecef_to_geodetic(x: float, y: float, z: float) -> tuple[float, float, float]:
    """WGS-84 geodetic latitude (deg), longitude (deg) and height (m) from ECEF (m)."""
    e2 = F_WGS84 * (2 - F_WGS84)
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - e2))
    for _ in range(6):
        n = RE / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - n
        lat = math.atan2(z, p * (1 - e2 * n / (n + h)))
    n = RE / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    h = p / math.cos(lat) - n
    return math.degrees(lat), math.degrees(lon), h


def body_axes(r: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Unit vectors X, Y, Z of the nominal body frame in the inertial frame."""
    z = r / np.linalg.norm(r)
    h = np.cross(r, v)
    y = h / np.linalg.norm(h)
    x = np.cross(y, z)
    return x, y, z


@dataclass
class Track:
    """Sampled orbit: times, geodetic coordinates, inertial state, air-relative velocity."""
    t: list[datetime]
    lat_deg: np.ndarray
    lon_deg: np.ndarray
    h_m: np.ndarray
    r_m: np.ndarray          # (n, 3) TEME
    v_m_s: np.ndarray        # (n, 3)
    vrel_m_s: np.ndarray     # (n, 3)
    step_s: float
    source: dict = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.t)

    @property
    def vrel_mag(self) -> np.ndarray:
        return np.linalg.norm(self.vrel_m_s, axis=1)

    @property
    def dates64(self) -> np.ndarray:
        return np.array([np.datetime64(x.replace(tzinfo=None), "s") for x in self.t])

    def mean_altitude_m(self) -> float:
        return float(self.h_m.mean())

    def ram_cos(self, normal_body) -> np.ndarray:
        """cos(angle) between a body-fixed outward normal and the incoming-air direction."""
        nb = np.asarray(normal_body, float)
        out = np.empty(len(self))
        for i in range(len(self)):
            x, y, z = body_axes(self.r_m[i], self.v_m_s[i])
            nrm = nb[0] * x + nb[1] * y + nb[2] * z
            u = self.vrel_m_s[i] / np.linalg.norm(self.vrel_m_s[i])
            out[i] = float(np.dot(nrm, u))
        return out


def sgp4_track(tle1: str, tle2: str, start: datetime, hours: float = 24.0,
               step_s: float = 30.0) -> Track:
    """Propagate a TLE with SGP4 and convert each point (method of D3 ``track``)."""
    from sgp4.api import Satrec, jday
    sat = Satrec.twoline2rv(tle1, tle2)
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    n = int(round(hours * 3600 / step_s))
    t, lat, lon, h, R, V, VR = [], [], [], [], [], [], []
    for k in range(n):
        tk = start + timedelta(seconds=k * step_s)
        jd, fr = jday(tk.year, tk.month, tk.day, tk.hour, tk.minute,
                      tk.second + tk.microsecond * 1e-6)
        e, r, v = sat.sgp4(jd, fr)
        if e:
            raise RuntimeError(f"SGP4 error {e} at {tk.isoformat()}")
        g = gmst_rad(jd + fr)
        c, s = math.cos(g), math.sin(g)
        r = np.array(r) * 1e3
        v = np.array(v) * 1e3
        la, lo, hh = ecef_to_geodetic(c * r[0] + s * r[1], -s * r[0] + c * r[1], r[2])
        t.append(tk); lat.append(la); lon.append(lo); h.append(hh)
        R.append(r); V.append(v)
        VR.append(v - np.cross([0.0, 0.0, OMEGA_E], r))
    return Track(t, np.array(lat), np.array(lon), np.array(h), np.array(R), np.array(V),
                 np.array(VR), step_s, {"tle1": tle1, "tle2": tle2, "start": start.isoformat(),
                                        "hours": hours, "step_s": step_s})


def eosat1_track(cfg=None, hours: float = 24.0, step_s: float = 30.0) -> Track:
    """Track of the EOSAT-1 TLE from ``orbit.yaml`` (read-only), starting at ``t0_epoch``."""
    from c2o_core import eosat1
    cfg = cfg or eosat1.load()
    o = cfg.orbit
    t0 = cfg.raw("orbit.yaml:t0_epoch")
    start = datetime.fromisoformat(str(t0).replace("Z", "+00:00")) if t0 else o.epoch
    return sgp4_track(o.tle1, o.tle2, start, hours, step_s)
