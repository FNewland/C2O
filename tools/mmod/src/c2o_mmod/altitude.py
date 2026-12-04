"""Mean WGS-84 geodetic altitude along an SGP4 track (second route for the orbit input).

The geodetic altitude depends only on |r_z| and the equatorial distance, both
invariant under the rotation about z between TEME and the Earth-fixed frame, so no
sidereal-time model is needed. books/D3 NUMBERS H1: 24 h from the TLE epoch at 30 s
steps gives 495.9 / 505.8 / 523.0 km (min / mean / max) for EOSAT-1.
"""
from __future__ import annotations

from datetime import timedelta

import numpy as np

A_WGS84 = 6378137.0
F_WGS84 = 1.0 / 298.257223563


def geodetic_altitude(r_m: np.ndarray) -> np.ndarray:
    """Geodetic altitude (m) of position vectors (n, 3), Bowring's iteration (5 passes)."""
    r = np.atleast_2d(np.asarray(r_m, float))
    e2 = F_WGS84 * (2 - F_WGS84)
    p = np.hypot(r[:, 0], r[:, 1])
    z = r[:, 2]
    lat = np.arctan2(z, p * (1 - e2))
    for _ in range(5):
        n = A_WGS84 / np.sqrt(1 - e2 * np.sin(lat) ** 2)
        h = p / np.cos(lat) - n
        lat = np.arctan2(z, p * (1 - e2 * n / (n + h)))
    n = A_WGS84 / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    return p / np.cos(lat) - n


def track_altitudes(tle1: str, tle2: str, start=None, hours: float = 24.0, step_s: float = 30.0) -> np.ndarray:
    from c2o_core.orbit import propagate_sgp4
    from sgp4.api import Satrec, WGS72
    from datetime import datetime, timezone
    if start is None:
        sat = Satrec.twoline2rv(tle1, tle2, WGS72)
        jd = sat.jdsatepoch + sat.jdsatepochF
        start = datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jd - 2451545.0)
    n = int(round(hours * 3600 / step_s))
    times = [start + timedelta(seconds=k * step_s) for k in range(n)]
    r, _ = propagate_sgp4(tle1, tle2, times)
    return geodetic_altitude(r)


def mean_geodetic_altitude(tle1: str, tle2: str, **kw) -> float:
    return float(np.mean(track_altitudes(tle1, tle2, **kw)))


__all__ = ["geodetic_altitude", "track_altitudes", "mean_geodetic_altitude"]
