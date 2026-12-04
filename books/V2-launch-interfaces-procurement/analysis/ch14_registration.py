#!/usr/bin/env python3
"""V2 Chapter 14 -- licensing, registration and insurance at the launch interface.

Computes the numbers of Chapter 14 and writes ch14_results.json:

  A  Registration Convention Art. IV orbital data from the EOSAT-1 TLE:
     nodal period (measured with SGP4 between ascending-node crossings, checked
     against the J2 secular-rate formula), inclination, apogee and perigee
     heights (SGP4 osculating extremes over one day; checked against a(1 +/- e)).
  B  Disposal: perigee-lowering delta-v from prop.yaml re-derived (vis-viva),
     with the Earth radius the config comment uses identified.
  C  Authorisation schedule against the X7 launch timeline (days before launch)
     from ISED N2 cl. 9, RSSSR ss. 7, 22, 23 and SXRPUG registration.
  D  Problem answers (registration data for a given TLE; ISS-orbit comparison).
"""
import json
import math
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import yaml
from sgp4.api import Satrec, jday, WGS72

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


orbit = load("orbit.yaml")
prop = load("subsystems/prop.yaml")
MU = 398600.4418          # km^3/s^2
RE = 6378.137             # km
J2 = 1.08262668e-3

R = {}


def rec(key, value, unit, note=""):
    R[key] = {"value": value, "unit": unit, "note": note}


def regdata(l1, l2, tag, days=1.0, step=5.0):
    sat = Satrec.twoline2rv(l1, l2)
    T0 = datetime(2000, 1, 1) + timedelta(days=0)
    yr = int(l1[18:20]); doy = float(l1[20:32])
    yr += 2000 if yr < 57 else 1900
    ep = datetime(yr, 1, 1) + timedelta(days=doy - 1)
    jd0, fr0 = jday(ep.year, ep.month, ep.day, ep.hour, ep.minute, ep.second + ep.microsecond * 1e-6)
    t = np.arange(0, days * 86400 + step, step)
    e, r, v = sat.sgp4_array(np.full(t.size, jd0), fr0 + t / 86400)
    assert not e.any()
    rn = np.linalg.norm(r, axis=1)
    # ascending-node crossings: z goes - to +
    z = r[:, 2]
    idx = np.where((z[:-1] < 0) & (z[1:] >= 0))[0]
    tc = t[idx] - z[idx] * step / (z[idx + 1] - z[idx])
    Tn = np.diff(tc).mean() / 60
    n_rev = float(l2[52:63])
    inc = float(l2[8:16]); ecc = float("0." + l2[26:33].strip())
    a_kep = (MU / (2 * math.pi * n_rev / 86400) ** 2) ** (1 / 3)
    # J2 secular: draconitic rate = n + dw/dt + dM/dt (first order)
    p = a_kep * (1 - ecc ** 2)
    nk = 2 * math.pi * n_rev / 86400
    ci = math.cos(math.radians(inc))
    k = 0.75 * J2 * (RE / p) ** 2
    n_drac = nk * (1 + k * ((5 * ci ** 2 - 1) + math.sqrt(1 - ecc ** 2) * (3 * ci ** 2 - 1)))
    rec(f"A.{tag}.nodal_period_sgp4", round(Tn, 2), "min", "mean interval between ascending nodes, SGP4, 1 day")
    rec(f"A.{tag}.period_from_n", round(1440 / n_rev, 2), "min", "1440 / mean motion (TLE)")
    rec(f"A.{tag}.nodal_period_J2_kozai_n", round(2 * math.pi / n_drac / 60, 2), "min",
        "first-order J2 draconitic period, TLE n taken as the unperturbed mean motion (approximate check)")
    # Independent route: SGP4 secular rates (no periodic terms): draconitic rate = Mdot + omega-dot
    rec(f"A.{tag}.nodal_period_secular", round(2 * math.pi / (sat.mdot + sat.argpdot), 2), "min",
        "2 pi /(Mdot + argp-dot), SGP4 secular rates (check, no periodic terms)")
    rec(f"A.{tag}.inclination", inc, "deg", "TLE")
    rec(f"A.{tag}.apogee_sgp4", round(rn.max() - RE, 1), "km", "max |r| - 6378.137 over 1 day (SGP4 osculating)")
    rec(f"A.{tag}.perigee_sgp4", round(rn.min() - RE, 1), "km", "min |r| - 6378.137 over 1 day (SGP4 osculating)")
    rec(f"A.{tag}.apogee_mean_elem", round(a_kep * (1 + ecc) - RE, 1), "km", "a(1+e) - Re, Kepler a, TLE e")
    rec(f"A.{tag}.perigee_mean_elem", round(a_kep * (1 - ecc) - RE, 1), "km", "a(1-e) - Re")
    rec(f"A.{tag}.mean_radius_minus_6371", round(rn.mean() - 6371.0, 1), "km",
        "mean |r| - 6371 km (spherical-Earth convention of orbit.yaml)")
    return rn


rn = regdata(orbit["tle_line1"], orbit["tle_line2"], "EOSAT1")
# Geodetic mean altitude on WGS-84 (series baseline quotes 505.8 km; D3 owns the explanation)
sat = Satrec.twoline2rv(orbit["tle_line1"], orbit["tle_line2"])
jd0, fr0 = jday(2026, 8, 20, 12, 0, 0)
t = np.arange(0, 86400, 10.0)
e, r, v = sat.sgp4_array(np.full(t.size, jd0), fr0 + t / 86400)
f = 1 / 298.257223563
e2 = f * (2 - f)
x, y, zc = r[:, 0], r[:, 1], r[:, 2]
pxy = np.hypot(x, y)
lat = np.arctan2(zc, pxy * (1 - e2))
for _ in range(5):
    N = RE / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    h = pxy / np.cos(lat) - N
    lat = np.arctan2(zc, pxy * (1 - e2 * N / (N + h)))
rec("A.EOSAT1.mean_geodetic_alt", round(float(h.mean()), 1), "km",
    "WGS-84 geodetic height averaged over 1 day (series baseline: 505.8 km)")
rec("A.EOSAT1.geodetic_alt_range", [round(float(h.min()), 1), round(float(h.max()), 1)], "km", "min / max")

# ------------------------------------------------------------------ B disposal check
for re_ in (6371.0, 6378.137):
    r1 = re_ + 513.0
    rp = re_ + 390.0
    dv = math.sqrt(MU / r1) - math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))
    rec(f"B.disposal_dv[Re={re_}]", round(dv * 1000, 1), "m/s", "prop.yaml formula, retrograde at r1")
# second method: small-burn approximation dv ~ v/4 * (r1 - rp)/r1
r1 = 6371.0 + 513.0
rec("B.disposal_dv_linear", round(math.sqrt(MU / r1) * (123.0 / r1) / 4 * 1000, 1), "m/s",
    "dv ~ (v/4) * (ra - rp)/a for a small perigee drop (check)")
rec("B.disposal_dv_config", 34.3, "m/s", "prop.yaml comment")
rec("B.residual_life_solmin", 4.2, "yr", "prop.yaml comment (513 x 390 km, CIRA-72 x 0.35)")
rec("B.residual_life_sustained_F70", 7.2, "yr", "prop.yaml comment, NRLMSIS 2.1 sustained F10.7 = 70")
rec("B.natural_decay_solmin", 14.2, "yr", "prop.yaml comment, no disposal burn")

# ------------------------------------------------------------------ C schedule
SCHED = [
    # item, latest day (rel. launch), basis
    ("ISED space station licence application filed", -365, "[ASSUMPTION] start 12 months out; coordination and ITU filing need time (N2 cl. 10, 19.2)"),
    ("RSSSA licence application complete", -225, "RSSSR s. 7 (180 d) before the s. 22 report at L-45"),
    ("RSSSA CDR report", -240, "RSSSR s. 20(3): within 45 d of the review [ASSUMPTION: CDR at L-285 d]"),
    ("Launch service agreement signed", -456, "Ch 6 payment schedule: signature at L-15 months"),
    ("Debris assessment to launch provider", -180, "SXRPUG deliverables / NASA-STD-8719.14 format [ASSUMPTION timing]"),
    ("Licences shown to launch provider", -90, "[ASSUMPTION] provider checks before integration"),
    ("18 SDS satellite registration", -60, "SXRPUG: by L-2 months"),
    ("ISED licence modified to operational", -60, "N2 cl. 9: at least 60 d before launch"),
    ("RSSSA launch report", -45, "RSSSR s. 22(1): at least 45 d before launch"),
    ("RSSSA operational report", 21, "RSSSR s. 23(1): within 21 d of becoming operational (after commissioning)"),
    ("UN registration via the State of registry", 60, "[ASSUMPTION] after launch, once the international designator exists"),
]
R["_schedule"] = SCHED
rec("C.RSSSA_decision_window", 180, "d", "RSSSR s. 7")
rec("C.ISED_operational", 60, "d before launch", "N2 cl. 9")
rec("C.RSSSA_launch_report", 45, "d before launch", "RSSSR s. 22(1)")
rec("C.RSSSA_post_report", 21, "d after operational", "RSSSR s. 23(1)")
rec("C.ISED_LEO_disposal", 5, "yr", "N2 cl. 15: LEO NGSO re-entry no later than 5 years after end of life, >= 90 % success")
rec("C.ISED_decom_notice", 6, "months", "N2 cl. 19.3")

rec("C.RSSSA_latest_complete_application", -(45 + 180), "d",
    "licence must exist to file the s.22 launch report at L-45; s.7 decision window 180 d")
rec("C.RSSSA_latest_months", round((45 + 180) / 30.44, 1), "months before launch", "")
dT = (R["A.EOSAT1.nodal_period_sgp4"]["value"] - R["A.EOSAT1.period_from_n"]["value"]) * 60
rec("A.EOSAT1.nodal_minus_1440_over_n", round(dT, 1), "s", "nodal period - 1440/n")

# ------------------------------------------------------------------ D problems
# P1: registration data for a given TLE (ISS-like deployment orbit, 400 km x 51.6 deg)
l1 = "1 99002U 26001B   26232.50000000  .00010000  00000-0  15000-3 0  9991"
l2 = "2 99002  51.6400 200.0000 0005000  30.0000 330.0000 15.50000000 00010"
regdata(l1, l2, "P1")


from datetime import date
L = date(2027, 9, 1)
for lbl, d in (("RSSSA_complete", 225), ("ISED_operational", 60), ("RSSSA_launch_report", 45)):
    rec(f"P7.{lbl}", (L - timedelta(days=d)).isoformat(), "date", f"L-{d} d for launch 2027-09-01")


def main():
    for k, v in R.items():
        if k.startswith("_"):
            continue
        print(f"{k:<40} {v['value']!s:>16} {v['unit']:<16} {v['note']}")
    (HERE / "ch14_results.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
