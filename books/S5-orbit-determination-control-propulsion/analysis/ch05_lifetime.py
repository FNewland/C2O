#!/usr/bin/env python3
"""S5 Ch 5 -- orbital lifetime of EOSAT-1 under atmospheric drag.

Computes every lifetime number quoted in Chapter 5:

  L1  Natural lifetime from 513 km, B = 77.9 kg/m^2, with the configuration's
      own method (prop.yaml): circular decay da/dt = -rho*sqrt(mu*a)/B,
      exponential CIRA-72-based density for MEAN activity and 0.35 x that for
      SOLAR MINIMUM, integrated to 120 km. Target values from prop.yaml:
      5.0 yr (mean) and 14.2 yr (solar minimum).
      Check: the same scaling reproduces brief 03's 450 km figures quoted in
      prop.yaml (1.67 yr mean, 4.8 yr minimum).
  L2  Closed-form scale-height estimate t ~ B*H/(rho0*sqrt(mu*a)) (limiting
      case of the integral for constant H) as an independent route.
  L3  NRLMSIS 2.1 global-mean density (spacecdf-common table, MIT) at constant
      F10.7 = 70, 140, 200 (Ap 12): lifetimes from 513 km. prop.yaml quotes
      4.7 yr at F10.7 = 140 and 33 yr at a sustained F10.7 = 70.
  L4  NRLMSIS 2.1 with the NOAA cycle-25 prediction and three cycle-26
      amplitudes (spacecdf-common f107_at), start 2026-08-20.
  L5  The same with the geometry-based ballistic coefficient (Sun-tracking
      wings, B = 21.3 kg/m^2; see ch05_projected_area.py).
  L6  Residual lifetime of the 513 x 390 km disposal orbit by orbit-averaged
      Gauss equations for a and e (exponential model, mean and minimum),
      against prop.yaml's 1.5 / 4.2 yr.

Run:  python3 -I ch05_lifetime.py [--json out.json]
Dependencies: numpy, pyyaml; spacecdf_common is imported from design/ (MIT).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))
from spacecdf_common.physics import disposal as scd  # noqa: E402

MU = 398600.4418e9        # m^3/s^2
RE = 6378.137e3           # m
B_CFG = 77.9              # kg/m^2, prop.yaml / manual 07
H0_KM = 513.0
STOP_KM = 120.0
MIN_SCALE = 0.35          # prop.yaml: solar minimum = 0.35 x CIRA-72 mean
DESIGN_SCALE = 1.136      # prop.yaml: design case F10.7 ~150 = 1.136 x mean

# Exponential atmosphere used by the configuration's decay method (prop.yaml
# cites the CIRA-72-based table of Vallado, Fundamentals of Astrodynamics,
# Table 8-4). Base altitude km, base density kg/m^3, scale height km.
# The values are needed to reproduce the configuration; the book does not
# reprint the table and uses NRLMSIS 2.1 as its open density model.
EXP_TABLE = [
    (100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
    (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523),
    (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546),
    (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515),
    (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
    (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05),
    (1000, 3.019e-15, 268.00),
]


def rho_exp(h_km: float, scale: float = 1.0) -> float:
    base = EXP_TABLE[0]
    for row in EXP_TABLE:
        if h_km >= row[0]:
            base = row
    h0, r0, H = base
    return scale * r0 * math.exp(-(h_km - h0) / H)


def scale_height_exp(h_km: float) -> float:
    base = EXP_TABLE[0]
    for row in EXP_TABLE:
        if h_km >= row[0]:
            base = row
    return base[2]


def life_circular(h0_km, B, rho_fn, stop_km=STOP_KM, max_years=200.0, t0=0.0,
                  return_history=False):
    """Integrate da/dt = -rho sqrt(mu a)/B with an adaptive step (RK2).

    rho_fn(h_km, t_years) -> kg/m^3. Returns years to stop_km.
    """
    a = RE + h0_km * 1e3
    t = 0.0
    hist = [(0.0, h0_km)]
    while True:
        h = (a - RE) / 1e3
        if h <= stop_km:
            break
        rho = rho_fn(h, t0 + t)
        dadt = -rho * math.sqrt(MU * a) / B            # m/s
        # step: limit altitude change to 0.5 km, at most 1 day
        dt = min(86400.0, 500.0 / abs(dadt))
        a_mid = a + 0.5 * dt * dadt
        h_mid = (a_mid - RE) / 1e3
        rho_m = rho_fn(h_mid, t0 + t + 0.5 * dt / 3.15576e7)
        a += dt * (-rho_m * math.sqrt(MU * a_mid) / B)
        t += dt / 3.15576e7
        if return_history:
            hist.append((t, (a - RE) / 1e3))
        if t > max_years:
            return (max_years, hist) if return_history else max_years
    return (t, hist) if return_history else t


def life_scale_height(h0_km, B, scale=1.0):
    """Closed form for constant H: t = B H (1/rho_f - 1/rho_0)/sqrt(mu a) ~ B H/(rho_0 sqrt(mu a))."""
    a = RE + h0_km * 1e3
    H = scale_height_exp(h0_km) * 1e3
    rho0 = rho_exp(h0_km, scale)
    return B * H / (rho0 * math.sqrt(MU * a)) / 3.15576e7


def gauss_avg_rates(a, e, B, rho_fn_h, n_pts=180):
    """Orbit-averaged da/dt, de/dt (m/s, 1/s) under tangential drag, non-rotating
    atmosphere: a_t = -rho v^2/(2B), da/dt = 2 a^2 v a_t/mu, de/dt = 2(e+cos nu) a_t / v.
    Averaged over mean anomaly via eccentric anomaly (dM = (1 - e cos E) dE)."""
    E = np.linspace(0.0, 2 * math.pi, n_pts, endpoint=False)
    r = a * (1 - e * np.cos(E))
    v2 = MU * (2 / r - 1 / a)
    v = np.sqrt(v2)
    cosnu = (np.cos(E) - e) / (1 - e * np.cos(E))
    h_km = (r - RE) / 1e3
    rho = np.array([rho_fn_h(x) for x in h_km])
    at = -rho * v2 / (2 * B)
    w = (1 - e * np.cos(E))
    dadt = np.mean(2 * a * a * v * at / MU * w)
    dedt = np.mean(2 * (e + cosnu) * at / v * w)
    return dadt, dedt


def life_eccentric(hp_km, ha_km, B, scale, stop_km=STOP_KM, max_years=100.0):
    """Orbit-averaged a, e decay until the perigee falls to stop_km."""
    rp, ra = RE + hp_km * 1e3, RE + ha_km * 1e3
    a, e = 0.5 * (rp + ra), (ra - rp) / (ra + rp)
    t = 0.0
    fn = lambda h: rho_exp(h, scale)  # noqa: E731
    while True:
        hp = (a * (1 - e) - RE) / 1e3
        if hp <= stop_km:
            break
        dadt, dedt = gauss_avg_rates(a, e, B, fn)
        dt = min(86400.0, 300.0 / abs(dadt))
        a += dadt * dt
        e = max(0.0, e + dedt * dt)
        t += dt / 3.15576e7
        if t > max_years:
            return max_years
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    out = {}

    # L1 configuration method
    mean = lambda h, t: rho_exp(h, 1.0)            # noqa: E731
    smin = lambda h, t: rho_exp(h, MIN_SCALE)      # noqa: E731
    out["L1_exp_mean_513_yr"] = life_circular(H0_KM, B_CFG, mean)
    out["L1_exp_min_513_yr"] = life_circular(H0_KM, B_CFG, smin)
    out["L1_check_exp_mean_450_yr"] = life_circular(450.0, B_CFG, mean)
    out["L1_check_exp_min_450_yr"] = life_circular(450.0, B_CFG, smin)
    out["rho_exp_mean_513"] = rho_exp(H0_KM)
    out["rho_design_513"] = rho_exp(H0_KM, DESIGN_SCALE)
    out["H_exp_513_km"] = scale_height_exp(H0_KM)

    # L2 scale-height closed form
    out["L2_scaleheight_mean_513_yr"] = life_scale_height(H0_KM, B_CFG, 1.0)
    out["L2_scaleheight_min_513_yr"] = life_scale_height(H0_KM, B_CFG, MIN_SCALE)

    # L3 NRLMSIS 2.1 global mean, constant F10.7
    for f in (70, 140, 200):
        fn = lambda h, t, f=f: scd.density_kg_m3(h, f)   # noqa: E731
        out[f"L3_msis_F{f}_513_yr"] = life_circular(H0_KM, B_CFG, fn)
        out[f"rho_msis_F{f}_513"] = scd.density_kg_m3(H0_KM, f)

    # L4 NRLMSIS 2.1 with solar-cycle scenarios, start 2026-08-20
    t_start = 2026 + (231.5) / 365.25
    out["start_year"] = t_start
    for sc in ("strong", "nominal", "weak"):
        fn = lambda h, t, sc=sc: scd.density_kg_m3(h, scd.f107_at(t, sc))  # noqa: E731
        out[f"L4_msis_cycle_{sc}_513_yr"] = life_circular(H0_KM, B_CFG, fn, t0=t_start)
    out["f107_at_start_nominal"] = scd.f107_at(t_start, "nominal")

    # L5 geometry-based B (orbit-mean projected area with Sun-tracking wings)
    m_wet, cd = 12.40, 2.2
    a_track = 0.082716 + 0.285912 * 2 / math.pi
    B_geo = m_wet / (cd * a_track)
    out["B_geo_kg_m2"] = B_geo
    out["L5_exp_mean_513_Bgeo_yr"] = life_circular(H0_KM, B_geo, mean)
    out["L5_exp_min_513_Bgeo_yr"] = life_circular(H0_KM, B_geo, smin)
    for sc in ("strong", "nominal", "weak"):
        fn = lambda h, t, sc=sc: scd.density_kg_m3(h, scd.f107_at(t, sc))  # noqa: E731
        out[f"L5_msis_cycle_{sc}_513_Bgeo_yr"] = life_circular(H0_KM, B_geo, fn, t0=t_start)
    fn70 = lambda h, t: scd.density_kg_m3(h, 70)  # noqa: E731
    out["L5_msis_F70_513_Bgeo_yr"] = life_circular(H0_KM, B_geo, fn70)

    # L6 disposal orbit residual lifetime
    out["L6_disposal_exp_mean_yr"] = life_eccentric(390.0, 513.0, B_CFG, 1.0)
    out["L6_disposal_exp_min_yr"] = life_eccentric(390.0, 513.0, B_CFG, MIN_SCALE)
    # check: eccentric routine in the circular limit reproduces L1
    out["L6_check_circular_limit_mean_yr"] = life_eccentric(512.999, 513.001, B_CFG, 1.0)

    for k, v in out.items():
        print(f"{k:40s} {v:.6g}" if isinstance(v, float) else f"{k:40s} {v}")
    if args.json:
        args.json.write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
