#!/usr/bin/env python3
"""S5 Ch 4 numbers: repeat ground tracks near EOSAT-1's orbit (worked example 4.2).

Repeat condition for a Sun-synchronous orbit: the Earth turns once relative to
the node in one mean solar day, so a track repeats after D days and R nodal
revolutions when the nodal period is T_N = 86400 D / R. Nodal rate from the J2
secular theory, u_dot = n [1 + 3/4 J2 (R/p)^2 sqrt(1-e^2)(3 cos^2 i - 1)]
+ 3/4 n J2 (R/p)^2 (5 cos^2 i - 1), with i the SSO inclination at each a.
EOSAT-1's present value of R/D comes from SGP4's own secular rates (mdot + argpdot).
Checks: Sentinel-2 143/10 against its published 786 km; SGP4 vs J2 nodal rate at
EOSAT-1's a; delta-v for the altitude change from the Hohmann expression and from
the small-change limit v da / (2a).
Run: python3 -I ch04_rgt_search.py   (writes ch04_rgt_search.json)
"""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path

from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
from c2o_core import orbit as CO  # noqa: E402

DAY = 86400.0


def nodal_revs_per_day(a, e=0.0, i=None):
    if i is None:
        i = CO.sso_inclination(a * 1e3, e)
    n = math.sqrt(A.MU / a**3)
    p = a * (1 - e * e)
    k = 0.75 * A.J2 * (A.RE / p) ** 2
    mdot = n * (1 + k * math.sqrt(1 - e * e) * (3 * math.cos(i) ** 2 - 1))
    wdot = n * k * (5 * math.cos(i) ** 2 - 1)
    node = -2 * k * n * math.cos(i)                      # J2 node rate
    earth_rel_node = A.OMEGA_E - node
    return (mdot + wdot) / earth_rel_node                 # nodal revs per Earth-node day


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); tf = A.tle_fields(cfg)
    a_k = A.a_kepler(tf["n_rev_day"])
    out = {}
    # EOSAT-1 now, from SGP4 secular rates (rad/min)
    udot = (sat.mdot + sat.argpdot) / 60.0
    nodedot = sat.nodedot / 60.0
    nu_sgp4 = udot / (A.OMEGA_E - nodedot)
    out["nu_sgp4_rev_per_day"] = nu_sgp4
    out["nu_J2_at_kepler_a"] = nodal_revs_per_day(a_k, tf["ecc"], math.radians(tf["inc_deg"]))
    out["nodal_period_min"] = 2 * math.pi / udot / 60
    out["anomalistic_period_min"] = 2 * math.pi / (sat.mdot / 60) / 60
    out["keplerian_period_min"] = 1440 / tf["n_rev_day"]
    out["track_shift_per_day_deg"] = (math.ceil(nu_sgp4) - nu_sgp4) * 360 / nu_sgp4
    out["adjacent_track_spacing_equator_km"] = 2 * math.pi * A.RE / nu_sgp4
    # J2 model bias at EOSAT-1 (to correct the target a found with the model)
    bias = nu_sgp4 - out["nu_J2_at_kepler_a"]
    out["model_bias_rev_day"] = bias
    # candidates R/D, D <= 30, within 0.1 rev/day
    cands = []
    for D in range(1, 31):
        for R in range(int((nu_sgp4 - 0.1) * D), int((nu_sgp4 + 0.1) * D) + 2):
            fr = Fraction(R, D)
            if fr.denominator != D:
                continue
            nu_t = R / D
            if abs(nu_t - nu_sgp4) > 0.1:
                continue
            a_t = brentq(lambda a: nodal_revs_per_day(a) + bias - nu_t, 6600, 7200, xtol=1e-9)
            da = a_t - a_k
            v1 = math.sqrt(A.MU / a_k)
            # Hohmann between circular radii
            at = 0.5 * (a_k + a_t)
            dv_h = (abs(math.sqrt(A.MU * (2 / a_k - 1 / at)) - v1)
                    + abs(math.sqrt(A.MU / a_t) - math.sqrt(A.MU * (2 / a_t - 1 / at)))) * 1e3
            dv_lin = v1 * 1e3 * abs(da) / (2 * a_k)
            cands.append({"R": R, "D": D, "nu": nu_t, "a_target_km": a_t, "da_km": da,
                          "dv_hohmann_m_s": dv_h, "dv_small_m_s": dv_lin,
                          "grid_spacing_km": 2 * math.pi * A.RE / R,
                          "i_sso_J2_deg": math.degrees(CO.sso_inclination(a_t * 1e3))})
    cands.sort(key=lambda c: abs(c["da_km"]))
    out["candidates"] = cands[:12]
    # the operations manual's "5-day near repeat": track offset after 5 days
    out["manual_5day_revs"] = 5 * nu_sgp4
    out["manual_5day_offset_km"] = (5 * nu_sgp4 - round(5 * nu_sgp4)) * out["adjacent_track_spacing_equator_km"]
    # drift of a repeat grid under drag at the design density (prop.yaml case)
    v = math.sqrt(A.MU / a_k) * 1e3
    aD = 6.45e-13 * v**2 / (2 * 77.9)
    dadt_m_day = -2 * aD * a_k * 1e3 / v * DAY
    dnu_da = (nodal_revs_per_day(a_k + 0.01) - nodal_revs_per_day(a_k - 0.01)) / 0.02   # rev/day per km
    out["drag_dadt_m_per_day"] = dadt_m_day
    out["dnu_da_rev_day_per_km"] = dnu_da
    sp = out["adjacent_track_spacing_equator_km"]
    for tdays in (10, 30):
        out[f"grid_drift_{tdays}d_km"] = sp * 0.5 * dnu_da * dadt_m_day / 1e3 * tdays**2
    out["days_to_2km_drift"] = math.sqrt(2.0 / (sp * 0.5 * abs(dnu_da * dadt_m_day / 1e3)))
    # how close the present orbit comes to the 198/13 repeat: track offset after 13 days
    out["offset_after_13d_km"] = (13 * nu_sgp4 - 198) * out["adjacent_track_spacing_equator_km"]
    # Sentinel-2 benchmark: 143 rev / 10 days; altitude from the J2 model (no bias)
    a_s2 = brentq(lambda a: nodal_revs_per_day(a) - 14.3, 6800, 7400, xtol=1e-9)
    out["sentinel2_a_km"] = a_s2; out["sentinel2_alt_above_RE_km"] = a_s2 - A.RE
    out["sentinel2_published_alt_km"] = 786.0
    out["sentinel2_grid_km"] = 2 * math.pi * A.RE / 143
    out["sentinel2_i_sso_deg"] = math.degrees(CO.sso_inclination(a_s2 * 1e3))
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch04_rgt_search.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
