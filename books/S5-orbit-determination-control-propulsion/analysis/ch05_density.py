#!/usr/bin/env python3
"""S5 Ch 5 -- thermospheric density at EOSAT-1's altitude.

D1  NRLMSIS 2.1 (pymsis) global-mean density, computed here directly: area-
    weighted mean over latitude, mean over longitude and local time (via UT),
    four seasons (days 80, 172, 264, 355 of 2026), Ap = 12 (daily = 81-day
    F10.7). Compared with the spacecdf-common tabulation of the same model
    (independent run, same inputs) at 513 km.
D2  Local variation at 513 km for F10.7 = 140: day/night and latitude range
    (max/min over the grid on one equinox day).
D3  Density ratios: F10.7 200/70 at 513 km; design density of prop.yaml
    (6.45e-13) expressed as an equivalent global-mean F10.7.
D4  Storm: Ap = 100 vs Ap = 12 at F10.7 = 140, ratio at 513 km.

Run:  python3 -I ch05_density.py
pymsis downloads nothing at run time when its data files are installed;
NRLMSIS source is under NRL terms (see TOOLS.md).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from pymsis import msis

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))
from spacecdf_common.physics import disposal as scd  # noqa: E402

DAYS = (80, 172, 264, 355)


def global_mean(alt_km, f107, ap=12.0, nlat=19, nlt=12):
    lats = np.linspace(-85, 85, nlat)
    w = np.cos(np.radians(lats))
    vals = []
    for d in DAYS:
        base = np.datetime64("2026-01-01T00:00") + np.timedelta64(d - 1, "D")
        times = base + (np.arange(nlt) * (24 // nlt)).astype("timedelta64[h]")
        out = msis.run(times, [0.0], lats, [alt_km], [f107] * nlt, [f107] * nlt,
                       [[ap] * 7] * nlt, version=2.1)
        rho = out[..., 0][:, 0, :, 0]          # (time, lat)
        vals.append(np.sum(rho.mean(axis=0) * w) / np.sum(w))
    return float(np.mean(vals))


def grid_range(alt_km, f107, ap=12.0):
    base = np.datetime64("2026-03-21T00:00")
    times = base + (np.arange(24)).astype("timedelta64[h]")
    lats = np.linspace(-85, 85, 35)
    out = msis.run(times, [0.0], lats, [alt_km], [f107] * 24, [f107] * 24, [[ap] * 7] * 24,
                   version=2.1)
    rho = out[..., 0]
    return float(rho.min()), float(rho.max())


def main():
    res = {}
    for f in (70, 140, 200):
        g = global_mean(513.0, f)
        t = scd.density_kg_m3(513.0, f)
        res[f] = (g, t)
        print(f"D1 F10.7={f:3d}: pymsis global mean {g:.4e}  spacecdf table {t:.4e}  ratio {g/t:.4f}")
    lo, hi = grid_range(513.0, 140)
    print(f"D2 F10.7=140 equinox grid at 513 km: min {lo:.3e} max {hi:.3e} ratio {hi/lo:.2f}")
    print(f"D3 ratio rho(F200)/rho(F70) at 513 km (pymsis) {res[200][0]/res[70][0]:.2f}")
    # equivalent F10.7 for the design density 6.45e-13 (bisection on the table)
    lo_f, hi_f = 65.0, 230.0
    for _ in range(40):
        mid = 0.5 * (lo_f + hi_f)
        if scd.density_kg_m3(513.0, mid) < 6.45e-13:
            lo_f = mid
        else:
            hi_f = mid
    print(f"D3 design density 6.45e-13 equals global-mean NRLMSIS 2.1 at F10.7 = {mid:.1f}")
    g12 = global_mean(513.0, 140, 12.0)
    g100 = global_mean(513.0, 140, 100.0)
    print(f"D4 storm Ap=100 vs Ap=12 at F10.7=140, 513 km: {g100:.3e} / {g12:.3e} = {g100/g12:.2f}")
    # densities at a few altitudes for the figure and the problems
    for h in (300, 400, 450, 513, 600):
        print(f"   h={h} km: F70 {global_mean(h,70):.3e}  F140 {global_mean(h,140):.3e}  F200 {global_mean(h,200):.3e}")


if __name__ == "__main__":
    main()
