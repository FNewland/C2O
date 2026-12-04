#!/usr/bin/env python3
"""L1 Chapter 3: the EOSAT-1 registration record (Registration Convention Art. IV(1)(d)).

Computes the four basic orbital parameters the Convention asks for (nodal period,
inclination, apogee, perigee) from the canonical EOSAT-1 TLE in
sim/configs/eosat1/orbit.yaml, by several routes, because the "same" apogee and
perigee differ by tens of kilometres depending on the convention used. The
chapter argues that the registration should state its method.

Routes
  A  Keplerian semi-major axis from the TLE mean motion (n -> a = (mu/n^2)^(1/3)),
     heights = a(1 +/- e) - R_E  (the convention of public catalogues that derive
     apogee/perigee from mean elements)
  B  SGP4-recovered (Brouwer) mean semi-major axis, heights = a(1 +/- e) - R_E
  C  Osculating geocentric radius from SGP4 over one day, max/min minus R_E
  D  Osculating geodetic height above the WGS-84 ellipsoid over one day (the
     config's 503-530 km range)
Nodal period
  J2 secular theory: T_N = 2 pi / (n + d omega/dt) with n the TLE mean motion
  Independent check: successive ascending-node crossings of the SGP4 state
Writes ch03_registration.json next to this file.
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

MU = 398600.4418           # km^3/s^2
RE = 6378.137              # km, WGS-84 equatorial
F_WGS84 = 1.0 / 298.257223563
J2 = 1.08262668e-3

orbit = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
l1, l2 = orbit["tle_line1"], orbit["tle_line2"]
n_revday = float(l2[52:63])
inc_deg = float(l2[8:16])
ecc = float("0." + l2[26:33].strip())
t0 = dt.datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))

# Period from mean motion (the O1 NUMBER_LOG value)
T_anom_min = 1440.0 / n_revday
n_rad = n_revday * 2 * math.pi / 86400.0

# Route A: Kepler a from n
a_kep = (MU / n_rad ** 2) ** (1.0 / 3.0)
A = {"a_km": a_kep, "apogee_km": a_kep * (1 + ecc) - RE, "perigee_km": a_kep * (1 - ecc) - RE}

# Route B: SGP4 Brouwer mean a (sat.a is in Earth radii of the WGS-72 model used by SGP4)
sat = Satrec.twoline2rv(l1, l2)
a_brouwer = sat.a * sat.radiusearthkm
B = {"a_km": a_brouwer, "apogee_km": a_brouwer * (1 + ecc) - RE, "perigee_km": a_brouwer * (1 - ecc) - RE}

# Nodal period from J2 secular rates, n taken as the TLE (Kozai) mean motion
p = a_brouwer * (1 - ecc ** 2)
ci = math.cos(math.radians(inc_deg))
omega_dot = 0.75 * n_rad * J2 * (RE / p) ** 2 * (5 * ci ** 2 - 1)      # rad/s, argument of perigee
raan_dot = -1.5 * n_rad * J2 * (RE / p) ** 2 * ci                       # rad/s
T_nodal_J2_min = 2 * math.pi / (n_rad + omega_dot) / 60.0
raan_dot_degday = math.degrees(raan_dot) * 86400.0

# Propagate one day at 10 s steps
jd0, fr0 = jday(t0.year, t0.month, t0.day, t0.hour, t0.minute, t0.second)
ts = np.arange(0.0, 86400.0 + 10.0, 10.0)
r = np.zeros((ts.size, 3)); v = np.zeros((ts.size, 3))
for k, t in enumerate(ts):
    e, rr, vv = sat.sgp4(jd0, fr0 + t / 86400.0)
    assert e == 0
    r[k] = rr; v[k] = vv
rn = np.linalg.norm(r, axis=1)
C = {"apogee_km": float(rn.max() - RE), "perigee_km": float(rn.min() - RE)}


def geodetic_h(x, y, z):
    """Height above WGS-84 (Bowring-style iteration); TEME treated as ECEF for height only
    (height does not depend on longitude)."""
    a = RE; b = a * (1 - F_WGS84); e2 = 1 - (b / a) ** 2
    pxy = math.hypot(x, y)
    lat = math.atan2(z, pxy * (1 - e2))
    for _ in range(8):
        N = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        h = pxy / math.cos(lat) - N
        lat = math.atan2(z, pxy * (1 - e2 * N / (N + h)))
    return h


hg = np.array([geodetic_h(*ri) for ri in r])
D = {"max_km": float(hg.max()), "min_km": float(hg.min()), "mean_km": float(hg.mean())}

# Independent check: nodal period from ascending-node crossings (z from - to +)
cross = []
for k in range(1, ts.size):
    if r[k - 1, 2] < 0 <= r[k, 2]:
        f = -r[k - 1, 2] / (r[k, 2] - r[k - 1, 2])
        cross.append(ts[k - 1] + f * (ts[k] - ts[k - 1]))
T_nodal_num_min = float(np.mean(np.diff(cross)) / 60.0)

out = {
    "inputs": {"tle_line2": l2, "mean_motion_rev_per_day": n_revday, "inclination_deg": inc_deg,
               "eccentricity": ecc, "t0_epoch": orbit["t0_epoch"], "R_E_km": RE, "mu": MU, "J2": J2},
    "period_from_mean_motion_min": round(T_anom_min, 2),
    "nodal_period_J2_min": round(T_nodal_J2_min, 2),
    "nodal_period_numerical_min": round(T_nodal_num_min, 2),
    "nodal_minus_anomalistic_s": round((T_nodal_J2_min - T_anom_min) * 60, 1),
    "raan_rate_deg_per_day": round(raan_dot_degday, 4),
    "route_A_kepler": {k: round(val, 1) for k, val in A.items()},
    "route_B_brouwer": {k: round(val, 1) for k, val in B.items()},
    "route_C_osculating_geocentric": {k: round(val, 1) for k, val in C.items()},
    "route_D_osculating_geodetic": {k: round(val, 1) for k, val in D.items()},
    "config_geodetic_range_km": [503, 530],
    "spread_of_apogee_across_routes_km": round(max(A["apogee_km"], B["apogee_km"], C["apogee_km"], D["max_km"])
                                               - min(A["apogee_km"], B["apogee_km"], C["apogee_km"], D["max_km"]), 1),
    "recommended_registration": {
        "nodal_period_min": round(T_nodal_J2_min, 1),
        "inclination_deg": round(inc_deg, 2),
        "apogee_km": round(A["apogee_km"]),
        "perigee_km": round(A["perigee_km"]),
        "method_note": "a from the TLE mean motion by Kepler's third law, heights a(1 +/- e) - 6378.137 km; reproducible from the published element set",
    },
}
# Registration latency in Canadian practice: ST/SG/SER.E/1221 (note verbale 23 Sep 2024,
# entered in the UN Register 4 Oct 2024) for objects launched 18 Jul 2023 (LEO 3) and
# 11 Nov 2023 (Transporter-9: AETHER-1/2, HERON Mk. II); Annex II reports the 23 Feb 2023
# re-entry of Kepler-1 (CASE).
d = dt.date
lat = {
    "LEO3_launch_to_note_verbale_days": (d(2024, 9, 23) - d(2023, 7, 18)).days,
    "Transporter9_launch_to_note_verbale_days": (d(2024, 9, 23) - d(2023, 11, 11)).days,
    "Transporter9_launch_to_UN_register_entry_days": (d(2024, 10, 4) - d(2023, 11, 11)).days,
    "Kepler1_reentry_to_note_verbale_days": (d(2024, 9, 23) - d(2023, 2, 23)).days,
}
out["registration_latency_SER_E_1221"] = lat
# Problem 3.3: registration parameters from given mean elements (route A, J2 nodal period)
def route_a(n_rd, e_, i_deg):
    n_ = n_rd * 2 * math.pi / 86400.0
    a_ = (MU / n_ ** 2) ** (1 / 3)
    p_ = a_ * (1 - e_ ** 2)
    wd = 0.75 * n_ * J2 * (RE / p_) ** 2 * (5 * math.cos(math.radians(i_deg)) ** 2 - 1)
    return {"a_km": round(a_, 1), "apogee_km": round(a_ * (1 + e_) - RE, 1), "perigee_km": round(a_ * (1 - e_) - RE, 1),
            "period_min": round(1440 / n_rd, 2), "nodal_period_min": round(2 * math.pi / (n_ + wd) / 60, 2)}
out["problems"] = {"P3.3_n15.10_e0.0012_i97.5": route_a(15.10, 0.0012, 97.5),
                   "P3.3_check_EOSAT1_routeA": route_a(n_revday, ecc, inc_deg)}
np.savez(HERE / "ch03_heights.npz", t_s=ts, h_geodetic_km=hg, h_geocentric_km=rn - RE)
(HERE / "ch03_registration.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=1))
