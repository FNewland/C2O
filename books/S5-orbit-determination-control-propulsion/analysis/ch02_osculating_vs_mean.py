#!/usr/bin/env python3
"""S5 Ch 2 numbers: osculating against mean semi-major axis and eccentricity (example 2.2).

Osculating a and e from SGP4 states over one orbit (10 s steps) and their orbit
means, against the Kepler a from the TLE mean motion and SGP4's Brouwer a. Check:
the closed-form J2 short-period amplitude in a for a near-circular orbit,
da = (3/2) J2 R^2 / a * sin^2 i * cos 2u (leading term, oscillation about the mean
with half-amplitude 3/2 J2 (R^2/a) sin^2 i), compared with half the peak-to-peak
of the osculating a. Also the two-body RK4 test case of section 2.5: relative
energy error after 1 day for steps of 10, 30, 60 and 120 s (the error ratio
between successive steps is reported to show the order of convergence).
Run: python3 -I ch02_osculating_vs_mean.py   (writes ch02_osculating_vs_mean.json, ..._series.npz)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402


def rk4_energy(h, r0, v0, t_end=86400.0):
    def f(y):
        r = y[:3]
        return np.concatenate([y[3:], -A.MU * r / np.linalg.norm(r) ** 3])
    y = np.concatenate([r0, v0]); n = int(round(t_end / h))
    E0 = np.dot(v0, v0) / 2 - A.MU / np.linalg.norm(r0)
    for _ in range(n):
        k1 = f(y); k2 = f(y + h / 2 * k1); k3 = f(y + h / 2 * k2); k4 = f(y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    E = np.dot(y[3:], y[3:]) / 2 - A.MU / np.linalg.norm(y[:3])
    return abs(E / E0 - 1)


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg); tf = A.tle_fields(cfg)
    T = 86400 / tf["n_rev_day"]
    ts = np.arange(0, T, 10.0)
    a, e, u = [], [], []
    for s in ts:
        r, v = A.teme_state(sat, t0 + timedelta(seconds=float(s)))
        c = A.rv2coe(r, v); a.append(c["a"]); e.append(c["e"]); u.append(c["u"])
    a, e, u = map(np.array, (a, e, u))
    i = math.radians(tf["inc_deg"])
    a_k = A.a_kepler(tf["n_rev_day"]); a_b = sat.a * sat.radiusearthkm
    out = {"a_kepler_km": a_k, "a_brouwer_km": a_b,
           "osc_a_mean_km": float(a.mean()), "osc_a_min_km": float(a.min()), "osc_a_max_km": float(a.max()),
           "osc_a_halfrange_km": float((a.max() - a.min()) / 2),
           "osc_e_mean": float(e.mean()), "osc_e_min": float(e.min()), "osc_e_max": float(e.max()),
           "closed_form_a_halfamp_km": 1.5 * A.J2 * A.RE**2 / a_b * math.sin(i) ** 2}
    out["osc_mean_minus_brouwer_km"] = out["osc_a_mean_km"] - a_b
    r0, v0 = A.teme_state(sat, t0)
    out["rk4_energy_error_1day"] = {str(h): rk4_energy(h, r0, v0) for h in (10.0, 30.0, 60.0, 120.0)}
    ee = out["rk4_energy_error_1day"]
    out["rk4_ratio_60_over_30"] = ee["60.0"] / ee["30.0"]
    out["rk4_ratio_120_over_60"] = ee["120.0"] / ee["60.0"]
    np.savez(HERE / "ch02_osculating_series.npz", t=ts, a=a, e=e, u=u)
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch02_osculating_vs_mean.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
