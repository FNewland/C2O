#!/usr/bin/env python3
"""S8 Chapter 3: worst-case, RSS and statistical (Monte Carlo) margin for EOSAT-1.

Follows the design-control-table method of Yuen (ed.), JPL 82-76, Ch. 1 sec. 1.3:
each uncertain line gets a design value with favourable and adverse tolerances
and a distribution (uniform, triangular, Gaussian); the margin mean and variance
are sums of the group means and variances; the criterion is mean - n sigma > 0
with n = 2 for telemetry and n = 3 for command links.

Case: HIGH rung (128 kbit/s) at Troll, 5 deg elevation, design margin from
ch03_downlink_budget.py. Tolerances are [ASSUMPTION] values typical of a CubeSat
S-band chain at PDR; the table is printed with the result.

Also: the uplink at 5 deg with its own tolerance set, and a Monte Carlo with a
correlated pair (PA output and feed loss both driven by unit temperature) as the
contrast case for Problem 3.9.

Run: python3 analysis/ch03_margin_statistics.py [--json f] [--samples out.npz]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("dl", HERE.parent / "ch03_downlink_budget.py")
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)
spec2 = importlib.util.spec_from_file_location("ul", HERE.parent / "ch03_uplink_budget.py")
ul = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(ul)

# (name, favourable dB, adverse dB, distribution); contribution to margin, design value 0
TOL_DL = [
    ("PA output power (temperature, supply)", +0.5, -1.0, "uniform"),
    ("Feed and implementation loss", +0.3, -0.5, "triangular"),
    ("Spacecraft antenna gain toward station", +1.0, -1.5, "uniform"),
    ("Atmospheric and polarisation loss", +0.3, -0.5, "triangular"),
    ("Ground station G/T", +0.75, -0.75, "gaussian"),
    ("Ground antenna pointing", 0.0, -0.3, "uniform"),
    ("Demodulator implementation (required Eb/N0)", +0.3, -0.7, "triangular"),
]
TOL_UL = [
    ("Ground EIRP (HPA setting, pointing)", +1.0, -1.0, "gaussian"),
    ("Spacecraft antenna gain toward station", +1.0, -1.5, "uniform"),
    ("Feed loss and receiver noise temperature", +0.3, -0.9, "triangular"),
    ("Atmospheric and polarisation loss", +0.3, -0.5, "triangular"),
    ("Receiver implementation (required Eb/N0)", +0.3, -1.0, "triangular"),
]


def moments(fav, adv, dist):
    a, b, c = adv, fav, 0.0   # low, high, mode
    if dist == "uniform":
        return (a + b) / 2, (b - a) ** 2 / 12
    if dist == "triangular":
        return (a + b + c) / 3, (a * a + b * b + c * c - a * b - a * c - b * c) / 18
    if dist == "gaussian":   # tolerances read as +/- 3 sigma about the midpoint
        return (a + b) / 2, ((b - a) / 6) ** 2
    raise ValueError(dist)


def sample(fav, adv, dist, n, rng):
    if dist == "uniform":
        return rng.uniform(adv, fav, n)
    if dist == "triangular":
        return rng.triangular(adv, 0.0, fav, n)
    return rng.normal((fav + adv) / 2, (fav - adv) / 6, n)


def analyse(design, tol, n_sigma, n=1_000_000, seed=1):
    mu = design + sum(moments(f, a, d)[0] for _, f, a, d in tol)
    var = sum(moments(f, a, d)[1] for _, f, a, d in tol)
    sd = math.sqrt(var)
    worst = design + sum(a for _, f, a, d in tol)
    rss_adv = design - math.sqrt(sum(a * a for _, f, a, d in tol))
    rng = np.random.default_rng(seed)
    s = design + sum(sample(f, a, d, n, rng) for _, f, a, d in tol)
    return {"design_db": design, "mean_db": mu, "sigma_db": sd,
            f"mean_minus_{n_sigma}sigma_db": mu - n_sigma * sd,
            "mean_minus_2sigma_db": mu - 2 * sd, "mean_minus_3sigma_db": mu - 3 * sd,
            "worst_case_db": worst, "rss_adverse_db": rss_adv,
            "mc_mean_db": float(s.mean()), "mc_sigma_db": float(s.std()),
            "mc_p0p135pct_db": float(np.percentile(s, 0.135)),
            "mc_p2p275pct_db": float(np.percentile(s, 2.275)),
            "mc_min_db": float(s.min())}, s


def main(samples=None):
    ttc, orbit, gs = dl.cfg()
    h, re = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
    tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}
    troll = next(s["g_t_db"] for s in gs if s["name"] == "Troll")
    d_dl = dl.downlink(ttc, h, re, troll, tiers["HIGH"], 5.0)["margin_db"]
    r_dl, s_dl = analyse(d_dl, TOL_DL, 2)
    d_ul = ul.uplink(ttc, h, re, 5.0, 800.0)["margin_db"]
    r_ul, _ = analyse(d_ul, TOL_UL, 3)
    # correlated case: PA power and feed loss both follow unit temperature
    rng = np.random.default_rng(7)
    n = 1_000_000
    u = rng.uniform(0, 1, n)                     # common temperature driver
    pa = 0.5 - 1.5 * u                           # hot (u=1) -> -1.0 dB, cold -> +0.5 dB
    feed = 0.3 - 0.8 * u                          # hot -> -0.5 dB
    rest = sum(sample(f, a, d, n, rng) for name, f, a, d in TOL_DL[2:])
    corr = d_dl + pa + feed + rest
    indep_sd = r_dl["sigma_db"]
    out = {
        "tolerances_dl": [{"line": nm, "fav": f, "adv": a, "dist": d,
                           "mean": moments(f, a, d)[0], "var": moments(f, a, d)[1]} for nm, f, a, d in TOL_DL],
        "tolerances_ul": [{"line": nm, "fav": f, "adv": a, "dist": d,
                           "mean": moments(f, a, d)[0], "var": moments(f, a, d)[1]} for nm, f, a, d in TOL_UL],
        "downlink_high_troll_5": r_dl,
        "uplink_5_800K": r_ul,
        "correlated_dl": {"mean_db": float(corr.mean()), "sigma_db": float(corr.std()),
                          "mean_minus_2sigma_db": float(corr.mean() - 2 * corr.std()),
                          "independent_sigma_db": indep_sd},
    }
    if samples:
        np.savez(samples, dl=s_dl[:200000], design=d_dl, mean=r_dl["mean_db"], sd=r_dl["sigma_db"],
                 worst=r_dl["worst_case_db"])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--samples")
    x = ap.parse_args()
    r = main(x.samples)
    print(json.dumps(r, indent=2))
    if x.json:
        Path(x.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
