#!/usr/bin/env python3
"""S3 ch. 15 -- array trending over the first year (Fig. 15.2) and how a degradation rate
is estimated from daily orbit-average generation.

Synthetic flight year starting at the TLE epoch (2026-08-20): one orbit-average value per
day.  'Truth':  G(d) = G_closed(beta_d, f_d, K_BOL) x r(d)^-2 x (1 - rate t) x 0.9876 x (1 + e_d)
  beta_d, r(d) from ch02_geometry.beta_year (analytic SSO + solar ephemeris),
  rate = 1.0 %/yr [ASSUMPTION: an illustrative flight rate between the trapped-radiation
  value of ch04 (<= 0.4 %/yr) and the configuration's 2.75 %/yr],
  0.9876 = the measured/closed-form ratio of WE15.1 (SADA re-acquisition),
  e_d = day-to-day scatter, 0.3 % (1 sigma) [ASSUMPTION: attitude and pointing variations,
  telemetry averaging].
Ground model used for the yield (as calibrated at commissioning, WE15.1):
  (a) closed form x 0.9876 with the Sun-distance factor, (b) the same without it (as eps_basic,
  which holds 1361 W/m2 all year), (c) raw generation with no geometry normalisation.
Fits: least-squares straight line of yield against time over windows of 90, 180 and 365 days.
Also: days to detect a 5 % loss of string group A (half the array on average) and the effect
of a 0.4 %/yr true rate.
Outputs: out/ch15_trending.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch02_geometry as g

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
out = {}
lines = []
rng = np.random.default_rng(20261201)


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.6g} {unit} {note}"
    print(s)
    lines.append(s)


RATE = 0.010
SCAT = 0.003
RATIO = 0.9876
yr = g.beta_year(days=366)
days = np.array([d for d, b, r in yr])
beta = np.array([b for d, b, r in yr])
rau = np.array([r for d, b, r in yr])
pred = np.array([g.gen_closed(b, g.eclipse_fraction_cyl(math.radians(b)), g.K_BOL)["total"] for b in beta]) * RATIO
t_yr = days / 365.25
truth = pred * rau ** -2 * (1 - RATE * t_yr)
meas = truth * (1 + SCAT * rng.standard_normal(days.size))
y_a = meas / (pred * rau ** -2)
y_b = meas / pred
y_c = meas / meas[0]
rec("sun_distance_factor_range_pct", 100 * (rau.min() ** -2 / rau.max() ** -2 - 1), "%", "peak to peak over the year")
rec("raw_generation_min_W", meas.min(), "W"); rec("raw_generation_max_W", meas.max(), "W")


def fit(y, n):
    tt = t_yr[:n]; yy = y[:n]
    A = np.vstack([np.ones(n), tt]).T
    c, res, *_ = np.linalg.lstsq(A, yy, rcond=None)
    r = yy - A @ c
    s2 = np.sum(r ** 2) / (n - 2)
    cov = s2 * np.linalg.inv(A.T @ A)
    return -c[1] / c[0], math.sqrt(cov[1, 1]) / c[0]


for n in (90, 180, 365):
    for lab, y in (("a", y_a), ("b", y_b), ("c", y_c)):
        r_, s_ = fit(y, n)
        rec(f"rate_{lab}_{n}d_pct_per_yr", 100 * r_, "%/yr")
        if lab == "a":
            rec(f"rate_a_{n}d_se_pct_per_yr", 100 * s_, "%/yr")
# 5 % loss of string A (string A carries about half the generation): yield step 2.5 %
step = 0.5 * 0.05
rec("stringA_5pct_yield_step_pct", 100 * step, "%")
rec("stringA_step_in_sigma_daily", step / SCAT, "", "one day's value")
rec("stringA_step_in_sigma_string", 0.05 / SCAT, "", "string-A yield channel alone")
# projected 3-year factor from the 365-day fit vs the configuration
r365, s365 = fit(y_a, 365)
rec("projected_age_3yr", 1 - 3 * r365, "", "from the 1-year fit")
rec("projected_age_3yr_2sigma_low", 1 - 3 * (r365 + 2 * s365), "")
rec("config_age_3yr", g.AGE_EOL, "")
# yields for the figure (weekly means)
wk = np.arange(0, 364, 7)
json.dump({"numbers": out, "days": days.tolist(), "beta": beta.tolist(), "meas": meas.tolist(),
           "pred": pred.tolist(), "y_a": y_a.tolist(), "y_b": y_b.tolist(), "y_c": y_c.tolist(),
           "rate_true": RATE}, open(OUT / "ch15_trending.json", "w"))
(OUT / "ch15_trending.log").write_text("\n".join(lines) + "\n")
