#!/usr/bin/env python3
"""S5 Ch 4 numbers: Sun-synchronous design of EOSAT-1 (worked example 4.1).

1. SSO inclination by the J2 condition with a = R_E + h (the textbook route),
   with the Kepler a from the TLE, with SGP4's Brouwer a, and by SGP4's secular
   rate (J2 + J2^2 + J4), checked by Cowell J2-J4 integrations at two inclinations
   interpolated to the Sun rate.
2. Benchmark: Sentinel-2 (786 km, 98.62 deg; S2-MISSION).
3. LTAN drift rate for inclination offsets and for the retired 98.0 and 97.45 deg.
4. Solar-gravity inclination drift for LTAN 10:00 (Cowell, 60 days, J2-J4 + Sun +
   Moon) and the LTAN error it builds up over the 2-year active phase (quadratic).
Run: python3 -I ch04_sso.py   (writes ch04_sso.json; about 3 min)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
import ch03_forces as Fz  # noqa: E402
from ch03_j2_rates import sat_with_inc, DEG_DAY  # noqa: E402
from c2o_core import orbit as CO  # noqa: E402

MIN_PER_YR = 365.25 * 4.0     # minutes of LTAN per (deg/day) of node-rate error per year


def i_sso_j2(a, e=0.0):
    return math.degrees(CO.sso_inclination(a * 1e3, e))


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg); tf = A.tle_fields(cfg)
    a_k = A.a_kepler(tf["n_rev_day"]); a_b = sat.a * sat.radiusearthkm
    sun = A.SUN_RATE * DEG_DAY
    out = {"sun_rate_deg_day": sun}
    out["i_sso_J2_h513_RE_deg"] = i_sso_j2(A.RE + 513.0)
    out["i_sso_J2_kepler_a_deg"] = i_sso_j2(a_k, tf["ecc"])
    out["i_sso_J2_brouwer_a_deg"] = i_sso_j2(a_b, tf["ecc"])
    out["i_sso_c2o_core_513_deg"] = out["i_sso_J2_h513_RE_deg"]       # c2o_core.orbit.sso_inclination
    lo, hi = 97.0, 98.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        (lo, hi) = (mid, hi) if sat_with_inc(sat, mid).nodedot / 60 * DEG_DAY < sun else (lo, mid)
    out["i_sso_sgp4_deg"] = 0.5 * (lo + hi)
    # Cowell J2-J4 check at 97.30 and 97.50 deg
    T = 86400 / tf["n_rev_day"]
    te = np.arange(0, 6 * 86400, 30.0)
    rates = []
    for inc in (97.30, 97.50):
        s0 = sat_with_inc(sat, inc)
        r, v = A.teme_state(s0, t0)
        sol = Fz.propagate(Fz.Model(t0=t0, j2=True, j3=True, j4=True), np.concatenate([r, v]),
                           te[-1], t_eval=te)
        rates.append(Fz.node_rate_fit(sol.t, sol.y, T)[0] * DEG_DAY)
    out["cowell_rates_97p30_97p50"] = rates
    out["i_sso_cowell_J2J4_deg"] = 97.30 + 0.20 * (sun - rates[0]) / (rates[1] - rates[0])
    # Sentinel-2 benchmark: 786 km mean altitude above R_E (circular)
    out["i_sso_sentinel2_786km_deg"] = i_sso_j2(A.RE + 786.0)
    out["sentinel2_published_deg"] = 98.62
    # LTAN drift
    for inc in (97.39, 97.45, 98.0):
        rate = sat_with_inc(sat, inc).nodedot / 60 * DEG_DAY
        out[f"node_rate_sgp4_{inc}_deg_day"] = rate
        out[f"ltan_drift_{inc}_min_per_yr"] = (rate - sun) * MIN_PER_YR
    out["ltan_drift_97.39_2yr_s"] = out["ltan_drift_97.39_min_per_yr"] * 2 * 60
    out["ltan_drift_97.45_2yr_h"] = out["ltan_drift_97.45_min_per_yr"] * 2 / 60
    out["ltan_drift_98.0_h_per_yr"] = out["ltan_drift_98.0_min_per_yr"] / 60
    # per 0.01 deg and 0.1 deg of inclination error (SGP4 secular, symmetric difference)
    d = (sat_with_inc(sat, 97.40).nodedot - sat_with_inc(sat, 97.38).nodedot) / 60 * DEG_DAY / 0.02
    out["dnode_di_sgp4_deg_day_per_deg"] = d
    out["ltan_drift_per_0p01deg_min_per_yr"] = d * 0.01 * MIN_PER_YR
    out["ltan_drift_per_0p1deg_min_per_yr"] = d * 0.1 * MIN_PER_YR
    # LTAN at epoch (c2o_core, mean Sun)
    out["ltan_epoch_h"] = CO.ltan_from_raan(math.radians(tf["raan_deg"]), t0)
    # Solar/lunar inclination drift (Cowell, 60 days)
    r, v = A.teme_state(sat, t0)
    te = np.arange(0, 60 * 86400, 60.0)
    res = {}
    for tag, kw in (("zonal", dict(j2=True, j3=True, j4=True)),
                    ("zonal_sun_moon", dict(j2=True, j3=True, j4=True, sun=True, moon=True)),
                    ("zonal_sun", dict(j2=True, j3=True, j4=True, sun=True))):
        sol = Fz.propagate(Fz.Model(t0=t0, days=61, **kw), np.concatenate([r, v]), te[-1],
                           t_eval=te, rtol=1e-10, atol=1e-9)
        h = np.cross(sol.y[:3].T, sol.y[3:].T)
        inc = np.degrees(np.arccos(h[:, 2] / np.linalg.norm(h, axis=1)))
        tm, im = Fz.orbit_mean(inc, sol.t, T)
        res[tag] = np.polyfit(tm / 86400, im, 1)[0]
    out["di_dt_deg_day"] = res
    di_sun = res["zonal_sun_moon"] - res["zonal"]
    out["di_dt_third_body_deg_per_yr"] = di_sun * 365.25
    # LTAN error after t from a linear inclination drift: dLTAN = 1/2 (dOmegadot/di)(di/dt) t^2
    for yrs in (1.0, 2.0):
        tdays = yrs * 365.25
        out[f"ltan_from_third_body_drift_{yrs:.0f}yr_min"] = 0.5 * d * di_sun * tdays**2 * 4.0
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch04_sso.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
