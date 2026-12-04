#!/usr/bin/env python3
"""S5 Ch 3 helper: global-mean NRLMSIS 2.1 density (pymsis) for the force ladder.

Ch 3 needs density only to size drag against the other forces; Ch 5 and D3 own
the density treatment. Global mean = area-weighted mean over latitude -85..85
(10 deg) and longitude 0..330 (30 deg) at 2026-08-20T12:00Z, Ap = 15, F10.7
(daily = 81-day mean) at the series solar cases 70, 140, 200 (D3). NRLMSIS 2.x is
NRL non-commercial licensed; pymsis downloads/builds it at install time and no
MSIS data or code is redistributed here.
"""
from __future__ import annotations

import math
import numpy as np

try:
    import pymsis
except ImportError:      # the ladder figure and H fit need it; other scripts do not
    pymsis = None

DATE = np.datetime64("2026-08-20T12:00")


def global_mean_density(alt_km, f107):
    if pymsis is None:
        raise ImportError("pymsis is required for ch03_density")
    lats = np.arange(-85, 86, 10.0)
    lons = np.arange(0, 360, 30.0)
    alts = np.atleast_1d(np.asarray(alt_km, float))
    out = pymsis.calculate(DATE, lons, lats, alts, f107, f107, [[15] * 7], version=2.1)
    rho = out[..., 0]                    # shape (1, lon, lat, alt) after squeeze of date
    rho = np.squeeze(rho, axis=0) if rho.ndim == 4 else rho
    w = np.cos(np.radians(lats))[None, :, None]
    return (rho * w).sum(axis=(0, 1)) / (w.sum() * len(lons))


def scale_height(h1, h2, f107):
    r1, r2 = global_mean_density([h1, h2], f107)
    return (h2 - h1) / math.log(r1 / r2)


if __name__ == "__main__":
    for f in (70, 140, 200):
        print(f, global_mean_density([400, 513, 600], f), "H(480-540) =", scale_height(480, 540, f))
