#!/usr/bin/env python3
"""S3 ch. 13 -- WE13.1: closed-form generation against the simulator over a year,
with the difference attributed term by term.

Inputs: out/ch13_sim_runs.json (run ch13_sim_runs.py first) -- 25 dates, orbits 2-3,
EOL, nominal attitude, tracking wings; per date the simulator's mean generation,
a deterministic replica of eps_basic with the logged SADA shaft angle, and the same
replica with perfect tracking (both with the propagator's sun fraction).
Closed form: ch02_geometry.gen_closed (cylindrical shadow, perfect tracking).

Decomposition of (closed form at the analytic beta) - (simulator), per date:
  d_beta    = closed(analytic beta) - closed(simulator beta)       ephemeris / propagator
  d_shadow  = closed(simulator beta) - replica(perfect tracking)   cylindrical vs SGP4 + conical
  d_sada    = replica(perfect tracking) - replica(logged shaft)    drive parked in eclipse
  d_noise   = replica(logged shaft) - simulator                    zero-mean panel noise
Independent check: the SADA term against a closed-form estimate of the re-acquisition
loss (drive parked through eclipse, 1 deg/s slew at eclipse exit).

Outputs: out/ch13_validation.json, out/ch13_validation.log
"""
from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np

import ch02_geometry as g

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
runs = json.loads((OUT / "ch13_sim_runs.json").read_text())
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": v if isinstance(v, (list, str)) else float(v), "unit": unit, "note": note}
    s = f"{k:<46s} {v if isinstance(v, (list, str)) else f'{v:.5g}'} {unit} {note}"
    print(s)
    lines.append(s)


T = runs["period_s"]
K = g.K_EOL
rec("K_EOL_closed", K, "W/m2", "ch02_geometry loss stack")
rec("K_eff_simulator", runs["year"][0]["k_eff_W_m2"], "W/m2", "eps_basic attributes at EOL")

# analytic beta for the same dates (the year runs start at the TLE epoch)
by = {d: b for d, b, r in g.beta_year(days=366)}
rows = []
for r in runs["year"]:
    d = r["day"]
    b_an = by[d]
    b_sim = r["beta_deg"]
    f_an = g.eclipse_fraction_cyl(math.radians(b_an))
    f_sim = g.eclipse_fraction_cyl(math.radians(b_sim))
    c_an = g.gen_closed(b_an, f_an, K)["total"]
    c_sim = g.gen_closed(b_sim, f_sim, K)["total"]
    row = {"day": d, "date": r["date"], "beta_an": b_an, "beta_sim": b_sim,
           "f_cyl_sim_beta": f_sim, "f_sim": 1 - r["sun_frac_mean"],
           "closed_an": c_an, "closed_simbeta": c_sim, "sim": r["gen_sim_W"],
           "rep_track": r["rep_track_W"], "rep_actual": r["rep_actual_W"],
           "d_beta": c_an - c_sim, "d_shadow": c_sim - r["rep_track_W"],
           "d_sada": r["rep_track_W"] - r["rep_actual_W"], "d_noise": r["rep_actual_W"] - r["gen_sim_W"],
           "diff_pct": 100 * (c_an - r["gen_sim_W"]) / r["gen_sim_W"],
           "diff_simbeta_pct": 100 * (c_sim - r["gen_sim_W"]) / r["gen_sim_W"]}
    rows.append(row)
    print(f"day {d:3d} beta an {b_an:6.2f} sim {b_sim:6.2f} | closed {c_an:6.3f} sim {r['gen_sim_W']:6.3f} "
          f"diff {row['diff_pct']:+.2f} % | beta {row['d_beta']:+.3f} shadow {row['d_shadow']:+.3f} "
          f"sada {row['d_sada']:+.3f} noise {row['d_noise']:+.3f}")

diffs = np.array([r["diff_pct"] for r in rows])
diffs_sb = np.array([r["diff_simbeta_pct"] for r in rows])
rec("year_diff_pct_min", diffs.min(), "%", "closed (analytic beta) - simulator")
rec("year_diff_pct_max", diffs.max(), "%")
rec("year_diff_pct_mean", diffs.mean(), "%")
rec("year_diff_simbeta_pct_min", diffs_sb.min(), "%", "closed at the simulator's own beta")
rec("year_diff_simbeta_pct_max", diffs_sb.max(), "%")
for key in ("d_beta", "d_shadow", "d_sada", "d_noise"):
    v = np.array([r[key] for r in rows])
    rec(f"{key}_W_min", v.min(), "W"); rec(f"{key}_W_max", v.max(), "W"); rec(f"{key}_W_mean", v.mean(), "W")
sp_ = np.array([100 * r["d_sada"] / r["sim"] for r in rows])
rec("d_sada_pct_min", sp_.min(), "%"); rec("d_sada_pct_max", sp_.max(), "%")
bd = np.array([r["beta_an"] - r["beta_sim"] for r in rows])
rec("beta_an_minus_sim_min", bd.min(), "deg"); rec("beta_an_minus_sim_max", bd.max(), "deg")
rec("sim_gen_min", min(r["sim"] for r in rows), "W"); rec("sim_gen_max", max(r["sim"] for r in rows), "W")

for d in (345, 90):
    r = next(x for x in rows if x["day"] == d)
    tag = f"day{d}"
    for k in ("beta_an", "beta_sim", "closed_an", "closed_simbeta", "sim", "rep_track", "rep_actual",
              "d_beta", "d_shadow", "d_sada", "d_noise", "diff_pct", "f_cyl_sim_beta", "f_sim"):
        rec(f"{tag}_{k}", r[k])
    tot = r["closed_an"] - r["sim"]
    rec(f"{tag}_total_W", tot, "W")
    rec(f"{tag}_sada_share", r["d_sada"] / tot, "", "fraction of the total difference")

# independent check of the SADA term: drive parked through eclipse, slews 1 deg/s at exit
r = next(x for x in rows if x["day"] == 345)
b = math.radians(r["beta_sim"])
f = r["f_sim"]
err0 = 360.0 * f            # deg the sun bearing moves while the drive is parked
err0 = err0 if err0 <= 180 else 360 - err0
rate = 1.0
# wing illumination factor cos(err) clipped at zero while err falls linearly to zero
# equivalent full-sun seconds lost = int (1 - max(0, cos e)) dt
e = np.linspace(0, err0, 200001)
lost_s = np.trapezoid(1 - np.maximum(0, np.cos(np.radians(e))), e) / rate
a_w = g.A_W
p_wing_sun = K * a_w * math.cos(b)
loss_W = p_wing_sun * lost_s / T
rec("sada_parked_bearing_change_deg", err0, "deg", "360 f")
rec("sada_lost_equivalent_s", lost_s, "s", "per orbit")
rec("sada_loss_closed_W", loss_W, "W", "K A_w cos(beta) t_lost / T")
rec("sada_loss_replica_W_day345", r["d_sada"], "W", "replica difference (second route)")
rec("sada_loss_pct_of_gen", 100 * loss_W / r["sim"], "%")
rec("sada_catchup_s", err0 / rate, "s")

# penumbra statistics from the propagator
rec("penumbra_fraction_typ", runs["year"][0]["penumbra_frac"], "", "ticks with 0 < sun fraction < 1")
rec("penumbra_s_per_orbit", runs["year"][0]["penumbra_frac"] * T, "s")

(OUT / "ch13_validation.json").write_text(json.dumps({"numbers": out, "rows": rows}, indent=1))
(OUT / "ch13_validation.log").write_text("\n".join(lines) + "\n")
