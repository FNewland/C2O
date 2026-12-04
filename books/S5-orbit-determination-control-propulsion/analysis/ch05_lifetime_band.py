#!/usr/bin/env python3
"""S5 Ch 5 -- Monte Carlo lifetime band for EOSAT-1 from 513 km.

Model: circular decay da/dt = -rho sqrt(mu a) C_D A / m, NRLMSIS 2.1 global-mean
density (spacecdf-common table), F10.7 from the NOAA cycle-25 prediction and the
cycle-26 scenarios of spacecdf-common, start 2026-08-20, stop at 120 km.

Uncertain inputs [ASSUMPTION, Ch 5 text]:
  C_D ~ Normal(2.2, 0.22)               (10 % 1-sigma, free-molecular uncertainty)
  area: configured A = 12.40/(2.2*77.9) m^2 (B = 77.9 at wet mass) (case CFG) or the geometry-based
        orbit mean 0.2647 m^2 (case GEO), each x Normal(1, 0.10)
  density model error: x LogNormal(0, 0.15), constant per sample
  solar activity: cycle-26 scenario drawn from {weak, nominal, strong} with equal
        probability; whole F10.7 series x Normal(1, 0.10)
Mass 12.40 kg (wet; propellant use ignored). N = 2000 samples per case, seed 5.

Outputs: median, 5th and 95th percentiles; probability that the lifetime
exceeds 5 years and 25 years. Arrays saved for the figure script with --npz.
Check: a sample with every factor at its nominal value reproduces
ch05_lifetime.py L4 (nominal cycle) to within the step error.

Run: python3 -I ch05_lifetime_band.py [--npz out.npz]
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch05_lifetime as L  # noqa: E402
from spacecdf_common.physics import disposal as scd  # noqa: E402

MU, RE = L.MU, L.RE
ALTS = np.array(scd._ALTS)
F107S = np.array(scd._F107S, float)
LOGRHO = np.array([row for _, row in scd._LOG_RHO])   # (nF, nAlt)
T0 = 2026 + 231.5 / 365.25
DAY = 86400.0
SCEN = ("weak", "nominal", "strong")


def log_rho(h_km, f107):
    """Vectorised bilinear interpolation in log10 density (clamped F10.7, linear extrapolation in h)."""
    f = np.clip(f107, F107S[0], F107S[-1])
    j = np.clip(np.searchsorted(F107S, f) - 1, 0, len(F107S) - 2)
    tf = (f - F107S[j]) / (F107S[j + 1] - F107S[j])
    i = np.clip(np.searchsorted(ALTS, h_km) - 1, 0, len(ALTS) - 2)
    th = (h_km - ALTS[i]) / (ALTS[i + 1] - ALTS[i])
    c0 = LOGRHO[j, i] + th * (LOGRHO[j, i + 1] - LOGRHO[j, i])
    c1 = LOGRHO[j + 1, i] + th * (LOGRHO[j + 1, i + 1] - LOGRHO[j + 1, i])
    return c0 + tf * (c1 - c0)


def run(area0, n=2000, seed=5, max_years=60.0, nominal_only=False):
    rng = np.random.default_rng(seed)
    if nominal_only:
        cd = np.array([2.2]); af = np.array([1.0]); dens = np.array([1.0])
        scen = np.array([1]); ff = np.array([1.0]); n = 1
    else:
        cd = rng.normal(2.2, 0.22, n)
        af = rng.normal(1.0, 0.10, n)
        dens = rng.lognormal(0.0, 0.15, n)
        scen = rng.integers(0, 3, n)
        ff = rng.normal(1.0, 0.10, n)
    bc = cd * area0 * af / 12.40                      # m^2/kg  (1/B)
    nd = int(max_years * 365.25)
    years = np.arange(nd) / 365.25
    fser = np.array([[scd.f107_at(T0 + y, s) for y in years] for s in SCEN])  # (3, nd)
    a = np.full(n, RE + 513e3)
    life = np.full(n, max_years)
    alive = np.ones(n, bool)
    hist_t, hist_h = [], []
    k = 0
    dt_sub = 0.1 * DAY
    while k < nd and alive.any():
        f = fser[scen, k] * ff
        for _ in range(10):                            # 0.1-day sub-steps
            h = (a - RE) / 1e3
            rho = 10 ** log_rho(h, f) * dens
            a = np.where(alive, a - rho * np.sqrt(MU * a) * bc * dt_sub, a)
            h = (a - RE) / 1e3
            died = alive & (h <= 120.0)
            life[died] = years[k]
            alive &= ~died
        if k % 30 == 0:
            hist_t.append(years[k]); hist_h.append((a - RE) / 1e3)
        k += 1
    return life, np.array(hist_t), np.array(hist_h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", type=Path)
    args = ap.parse_args()
    a_cfg = 12.40 / (2.2 * 77.9)          # keeps B = 77.9 kg/m^2 at the wet mass
    a_geo = 0.082716 + 0.285912 * 2 / math.pi
    lnom, _, _ = run(a_cfg, nominal_only=True)
    print(f"check: nominal sample, configured area: {lnom[0]:.2f} yr (ch05_lifetime L4 nominal 9.60 yr)")
    out = {}
    for name, area in (("CFG", a_cfg), ("GEO", a_geo)):
        life, ht, hh = run(area)
        p5, p50, p95 = np.percentile(life, [5, 50, 95])
        print(f"{name}: A0={area:.4f} m2  median {p50:.2f} yr  5th {p5:.2f}  95th {p95:.2f}  "
              f"P(>5 yr) {np.mean(life > 5):.3f}  P(>25 yr) {np.mean(life > 25):.3f}")
        out[name] = life
    if args.npz:
        np.savez(args.npz, cfg=out["CFG"], geo=out["GEO"])


if __name__ == "__main__":
    main()
