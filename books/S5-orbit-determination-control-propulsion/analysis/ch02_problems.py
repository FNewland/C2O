#!/usr/bin/env python3
"""S5 Ch 2 problem answers (numerical parts). Run: python3 -I ch02_problems.py"""
import json, math, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402

out = {}
d = math.degrees
# P2.1
c = A.rv2coe([7000.0, 0.0, 0.0], [0.0, 1.0, 7.5])
out["p1"] = {"a_km": c["a"], "e": c["e"], "i_deg": d(c["i"]), "raan_deg": d(c["raan"]),
             "argp_deg": d(c["argp"]), "nu_deg": d(c["nu"])}
# P2.2 circular polar
r = [6878.0, 0.0, 0.0]; v = [0.0, 0.0, math.sqrt(A.MU / 6878.0)]
c = A.rv2coe(r, v); q = A.rv2equinoctial(r, v)
out["p2"] = {"a_km": c["a"], "e": c["e"], "i_deg": d(c["i"]), "raan_deg": d(c["raan"]), "u_deg": d(c["u"]),
             "equinoctial": {k: float(x) for k, x in q.items()}, "v_km_s": v[2]}
# P2.3 TEME -> ITRF longitude at t0
f = json.loads((HERE / "ch02_frames_time.json").read_text())
rt = np.array(f["r_teme_km"]); th = math.radians(f["gmst82_deg"])
re = A.rot3(th) @ rt
out["p3"] = {"gmst_deg": f["gmst82_deg"], "r_teme_km": f["r_teme_km"], "r_ecef_km": re.tolist(),
             "lon_deg": d(math.atan2(re[1], re[0])), "right_ascension_deg": d(math.atan2(rt[1], rt[0]))}
# P2.4 GPS week 2432, SOW 388818 -> UTC (GPS-UTC = 18 s in 2026)
g = datetime(1980, 1, 6, tzinfo=timezone.utc) + timedelta(weeks=2432, seconds=388818) - timedelta(seconds=18)
out["p4_utc"] = g.isoformat()
# P2.5 height differences: true 6371 km sphere and the sim's scaled ellipsoid vs WGS-84
b_w = A.RE * (1 - A.F); b_s = 6371.0 * (1 - A.F)
out["p5"] = {"sphere_minus_wgs84_equator_km": A.RE - 6371.0, "sphere_minus_wgs84_pole_km": 6371.0 - b_w,
             "simellipsoid_vs_wgs84_equator_km": A.RE - 6371.0, "simellipsoid_vs_wgs84_pole_km": b_w - b_s}
# P2.6 RK4 energy error (from ch02_osculating_vs_mean.json)
o = json.loads((HERE / "ch02_osculating_vs_mean.json").read_text())
out["p6"] = o["rk4_energy_error_1day"]
out["p6_step_for_1e-9_s"] = 10.0 * (1e-9 / o["rk4_energy_error_1day"]["10.0"]) ** (1 / 5)
# P2.7 Keplerian position from TLE mean elements vs SGP4 at epoch
cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg); tf = A.tle_fields(cfg)
rk, vk = A.coe2rv(A.a_kepler(tf["n_rev_day"]), tf["ecc"], math.radians(tf["inc_deg"]), math.radians(tf["raan_deg"]),
                  math.radians(tf["argp_deg"]), math.radians(tf["M_deg"]))
rs, vs = A.teme_state(sat, t0)
dr = rs - rk
R = rs / np.linalg.norm(rs); W = np.cross(rs, vs); W /= np.linalg.norm(W); S = np.cross(W, R)
out["p7"] = {"diff_norm_km": float(np.linalg.norm(dr)), "radial_km": float(dr @ R), "along_km": float(dr @ S),
             "cross_km": float(dr @ W)}
# P2.8 vis-viva at the T-0 osculating state
out["p8"] = {"r_km": f["r_norm_km"], "a_osc_km": f["osc_a_km"],
             "v_visviva_km_s": math.sqrt(A.MU * (2 / f["r_norm_km"] - 1 / f["osc_a_km"])), "v_sgp4_km_s": f["v_norm_km_s"],
             "v_circular_at_r_km_s": math.sqrt(A.MU / f["r_norm_km"])}
print(json.dumps(out, indent=2)); (HERE / "ch02_problems.json").write_text(json.dumps(out, indent=2))
