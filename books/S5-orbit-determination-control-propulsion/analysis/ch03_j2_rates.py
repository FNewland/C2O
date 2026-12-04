#!/usr/bin/env python3
"""S5 Ch 3 numbers: secular J2 rates for EOSAT-1 and their checks.

Worked example 3.1. Closed-form J2 rates (node, perigee, mean anomaly) with the
Kepler and the Brouwer semi-major axis; checked against (1) SGP4's own secular
node rate (Satrec.nodedot, J2 + J2^2 + J4 terms), (2) a Cowell integration with
J2 only and with J2-J4 over 10 days, (3) the 60-day SGP4 node fit of
00_baseline_check (H1d). Also the J4 share of the node rate, the sensitivity of
the node rate to a and i, and the critical inclination.
Run: python3 -I ch03_j2_rates.py   (writes ch03_j2_rates.json)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
from sgp4.api import Satrec, WGS72

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
import ch03_forces as Fz  # noqa: E402

DEG_DAY = 180 / math.pi * 86400


def j2_rates(a, e, i):
    n = math.sqrt(A.MU / a**3)
    p = a * (1 - e * e)
    k = 1.5 * n * A.J2 * (A.RE / p) ** 2
    node = -k * math.cos(i)
    argp = 0.5 * k * (5 * math.cos(i) ** 2 - 1)
    mdot = 0.5 * k * math.sqrt(1 - e * e) * (3 * math.cos(i) ** 2 - 1)
    return n, node, argp, mdot


def sat_with_inc(sat0, inc_deg):
    s = Satrec()
    s.sgp4init(WGS72, "i", sat0.satnum, sat0.jdsatepoch + sat0.jdsatepochF - 2433281.5,
               sat0.bstar, sat0.ndot, sat0.nddot, sat0.ecco, sat0.argpo, math.radians(inc_deg),
               sat0.mo, sat0.no_kozai, sat0.nodeo)
    return s


def main():
    cfg = A.load_cfg(); tf = A.tle_fields(cfg); sat = A.satrec(cfg); t0 = A.epoch(cfg)
    i = math.radians(tf["inc_deg"]); e = tf["ecc"]
    a_k = A.a_kepler(tf["n_rev_day"]); a_b = sat.a * sat.radiusearthkm
    out = {"inc_deg": tf["inc_deg"], "a_kepler_km": a_k, "a_brouwer_km": a_b,
           "sun_rate_deg_day": A.SUN_RATE * DEG_DAY}
    for tag, a in (("kepler", a_k), ("brouwer", a_b)):
        n, node, argp, mdot = j2_rates(a, e, i)
        out[f"node_J2_{tag}_deg_day"] = node * DEG_DAY
        out[f"argp_J2_{tag}_deg_day"] = argp * DEG_DAY
        out[f"mdot_J2_{tag}_deg_day"] = mdot * DEG_DAY
        out[f"argp_period_{tag}_day"] = 360 / abs(argp * DEG_DAY)
    out["sgp4_nodedot_deg_day"] = sat.nodedot / 60 * DEG_DAY   # rad/min -> deg/day
    out["sgp4_argpdot_deg_day"] = sat.argpdot / 60 * DEG_DAY
    # SGP4 secular rate with J2 only part removed: J4 + J2^2 share
    out["sgp4_minus_J2brouwer_deg_day"] = out["sgp4_nodedot_deg_day"] - out["node_J2_brouwer_deg_day"]
    # SSO inclination by SGP4's secular rate (bisection)
    lo, hi = 97.0, 98.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        rate = sat_with_inc(sat, mid).nodedot / 60 * DEG_DAY
        if rate < out["sun_rate_deg_day"]:
            lo = mid
        else:
            hi = mid
    out["i_sso_sgp4_secular_deg"] = 0.5 * (lo + hi)
    out["sgp4_residual_at_9739_deg_day"] = out["sgp4_nodedot_deg_day"] - out["sun_rate_deg_day"]
    # Cowell: J2 only and J2-J4, 10 days, from the SGP4 osculating state at t0
    r, v = A.teme_state(sat, t0)
    y0 = np.concatenate([r, v])
    T = 86400 / tf["n_rev_day"]
    te = np.arange(0, 10 * 86400, 30.0)
    for tag, kw in (("J2", dict(j2=True)), ("J2J3J4", dict(j2=True, j3=True, j4=True))):
        sol = Fz.propagate(Fz.Model(t0=t0, **kw), y0, te[-1], t_eval=te)
        rate, _, _ = Fz.node_rate_fit(sol.t, sol.y, T)
        out[f"cowell_node_{tag}_deg_day"] = rate * DEG_DAY
    out["cowell_J4share_deg_day"] = out["cowell_node_J2J3J4_deg_day"] - out["cowell_node_J2_deg_day"]
    # closed-form J4 secular node term for a circular orbit (first order in J4):
    # dOmega/dt|J4 = -(15/4) n J4 (R/a)^4 cos i (7/4 sin^2 i - 1)   [rad/s], from Lagrange
    n_b = math.sqrt(A.MU / a_b**3)
    j4 = -15 / 4 * n_b * A.J4 * (A.RE / a_b) ** 4 * math.cos(i) * (7 / 4 * math.sin(i) ** 2 - 1)
    out["closed_J4_node_deg_day"] = j4 * DEG_DAY
    # sensitivities (J2, Kepler a)
    n, node, _, _ = j2_rates(a_k, e, i)
    out["dnode_da_deg_day_per_km"] = -3.5 * node / a_k * DEG_DAY
    out["dnode_di_deg_day_per_deg"] = (1.5 * n * A.J2 * (A.RE / a_k) ** 2 * math.sin(i)) * DEG_DAY * math.pi / 180
    out["critical_inclination_deg"] = [math.degrees(math.acos(math.sqrt(0.2))),
                                       180 - math.degrees(math.acos(math.sqrt(0.2)))]
    # 60-day SGP4 node fit from the baseline run (H1d), for comparison
    bj = json.loads((HERE / "baseline_out.json").read_text())
    out["sgp4_60d_fit_deg_day_H1d"] = bj["H1_orbit"]["node_rate_sgp4_60d_deg_day"]
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch03_j2_rates.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
