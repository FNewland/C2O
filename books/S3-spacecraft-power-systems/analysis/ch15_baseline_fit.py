#!/usr/bin/env python3
"""S3 ch. 15 -- WE15.1: commissioning baseline from (simulated) housekeeping telemetry.

Telemetry: out/ch13_sim_runs.json 'comm' -- the production EPS+TCS models, BOL, six days
after the TLE epoch, nominal attitude, nominal profile, 3 orbits at 10 s.  The fit uses
only what the ground receives: power_gen (0x0107), power_cons (0x0106), string currents
(0x0103/0x0104) with bus voltage (0x0105), the sun vector in body axes (AOCS, 0x02B3-B5),
the SADA shaft angle (0x0133) and the sun fraction from the flight-dynamics eclipse
prediction.

  projected area  A(t) = sum_faces A_f max(0, n_f . s) + A_wings max(0, n(theta) . s)
  model           P_gen(t) = K x A(t) x sun_fraction(t)
  fit             K = sum(P A') / sum(A'^2) over sunlit samples (A' = A x sun fraction),
                  orbits 2-3 (orbit 1 discarded: SADA start-up), standard error from residuals.
Second route: the same fit on (I_A + I_B) x V_bus.
Then: measured orbit-average generation and load against the closed-form prediction at
the day's beta (BOL), measured margin per orbit, and the EOL projection with the measured K.
Outputs: out/ch15_baseline_fit.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch02_geometry as g

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
runs = json.loads((OUT / "ch13_sim_runs.json").read_text())
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.6g} {unit} {note}"
    print(s)
    lines.append(s)


tr = runs["comm"]["trace"]
T = runs["period_s"]; DT = runs["dt_s"]
n = len(tr["t_s"])
sp = g.sp
faces = [("px", (1, 0, 0)), ("mx", (-1, 0, 0)), ("py", (0, 1, 0)), ("my", (0, -1, 0)), ("pz", (0, 0, 1))]
aw = g.A_W
A = np.zeros(n)
for k in range(n):
    s = (tr["sx"][k], tr["sy"][k], tr["sz"][k])
    if s == (0.0, 0.0, 0.0):
        continue
    a = sum(sp[f + "_area_m2"] * max(0.0, nn[0] * s[0] + nn[1] * s[1] + nn[2] * s[2]) for f, nn in faces)
    th = math.radians(tr["sada"][k])
    a += aw * max(0.0, math.cos(th) * s[0] + math.sin(th) * s[2])
    A[k] = a
sf = np.array(tr["sunfrac"]); ecl = np.array(tr["ecl"])
sf = np.where(ecl > 0, 0.0, sf)
Ap = A * sf
P = np.array(tr["gen"]); Pc = np.array(tr["cons"])
Pstr = (np.array(tr["ia"]) + np.array(tr["ib"])) * np.array(tr["vbus"])
win = slice(int(T / DT), int(3 * T / DT))
m = np.zeros(n, bool); m[win] = True; m &= Ap > 0.01
for name, y in (("gen", P), ("strings", Pstr)):
    K = np.sum(y[m] * Ap[m]) / np.sum(Ap[m] ** 2)
    res = y[m] - K * Ap[m]
    se = np.sqrt(np.sum(res ** 2) / (m.sum() - 1) / np.sum(Ap[m] ** 2))
    rec(f"K_fit_{name}", K, "W/m2"); rec(f"K_se_{name}", se, "W/m2"); rec(f"resid_rms_{name}", res.std(), "W")
K_fit = out["K_fit_gen"]["value"]
rec("K_design_BOL", g.K_BOL, "W/m2")
rec("K_fit_over_design", K_fit / g.K_BOL, "")
rec("n_samples", m.sum(), "")
# orbit averages over orbits 2-3
gen_avg = P[win].mean(); load_avg = Pc[win].mean()
beta = float(np.mean(np.array(tr["beta"])[win]))
f_cyl = g.eclipse_fraction_cyl(math.radians(beta))
pred = g.gen_closed(beta, f_cyl, g.K_BOL)["total"]
rec("beta_day6_sim_deg", beta, "deg")
rec("gen_measured_W", gen_avg, "W"); rec("gen_predicted_closed_W", pred, "W", "closed form, BOL, day's beta")
rec("gen_meas_minus_pred_pct", 100 * (gen_avg / pred - 1), "%")
rec("load_measured_W", load_avg, "W"); rec("load_design_W", 22.9, "W")
rec("margin_measured_Wh", (gen_avg - load_avg) * T / 3600, "Wh/orbit")
rec("margin_predicted_Wh", (pred - 22.9) * T / 3600, "Wh/orbit", "closed form vs 22.9 W")
soc = np.array(tr["soc"])
rec("soc_min_orbit2_3", soc[win].min(), "%")
# EOL projection with the measured baseline: K_fit x age; geometry from the closed form,
# the SADA re-acquisition loss carried as the measured ratio (gen measured / closed form)
ratio = gen_avg / pred
g_eol = g.gen_closed(-30.66, 0.35756, K_fit * g.AGE_EOL)["total"] * ratio
rec("measured_over_closed_ratio", ratio, "")
rec("gen_EOL_projected_W", g_eol, "W", "worst beta, measured K x 0.9175 x measured/closed ratio")
rec("margin_EOL_projected_Wh", (g_eol - 22.9) * T / 3600, "Wh/orbit", "vs 35.9 Wh predicted (H6.1)")
# COM-001 checks
rec("com001_eclipse_soc_rate_pct_min", 22.9 / 100 * 100 / 60, "%/min", "nominal load, limit 1.5 %/min")
rec("com001_sunpoint_EOL_W", 0.300 * g.K_EOL, "W", "card says about 74 W")

# string-by-string fit, healthy and 4 %-weak string A runs
def string_fit(trace):
    nn = len(trace["t_s"])
    aA = np.zeros(nn); aB = np.zeros(nn)
    for k in range(nn):
        s = (trace["sx"][k], trace["sy"][k], trace["sz"][k])
        if s == (0.0, 0.0, 0.0):
            continue
        th = math.radians(trace["sada"][k])
        wing = 0.5 * aw * max(0.0, math.cos(th) * s[0] + math.sin(th) * s[2])
        aA[k] = (sp["px_area_m2"] * max(0.0, s[0]) + sp["py_area_m2"] * max(0.0, s[1])
                 + sp["pz_area_m2"] * max(0.0, s[2]) + wing)
        aB[k] = (sp["mx_area_m2"] * max(0.0, -s[0]) + sp["my_area_m2"] * max(0.0, -s[1]) + wing)
    sfx = np.where(np.array(trace["ecl"]) > 0, 0.0, np.array(trace["sunfrac"]))
    vb = np.array(trace["vbus"])
    resd = {}
    for lab, a, i in (("A", aA * sfx, np.array(trace["ia"])), ("B", aB * sfx, np.array(trace["ib"]))):
        mm = np.zeros(nn, bool); mm[win] = True; mm &= a > 0.005
        y = i * vb
        Kx = np.sum(y[mm] * a[mm]) / np.sum(a[mm] ** 2)
        r = y[mm] - Kx * a[mm]
        se = np.sqrt(np.sum(r ** 2) / (mm.sum() - 1) / np.sum(a[mm] ** 2))
        resd[lab] = (Kx, se)
    return resd


for run in ("comm", "comm_weak"):
    rr = string_fit(runs[run]["trace"])
    for lab in ("A", "B"):
        rec(f"{run}_K_{lab}", rr[lab][0], "W/m2"); rec(f"{run}_K_{lab}_se", rr[lab][1], "W/m2")
    rec(f"{run}_KA_over_KB", rr["A"][0] / rr["B"][0], "")
    rec(f"{run}_gen_avg_W", np.mean(np.array(runs[run]["trace"]["gen"])[win]), "W")
rw = string_fit(runs["comm_weak"]["trace"])
rec("weak_detect_sigma", (1 - rw["A"][0] / rw["B"][0]) / math.hypot(rw["A"][1] / rw["A"][0], rw["B"][1] / rw["B"][0]), "",
    "4 % deficit in units of the ratio's standard error")
u_cal = 0.01   # [ASSUMPTION] gain uncertainty of each string-current channel (1 sigma)
rec("weak_detect_sigma_cal", (1 - rw["A"][0] / rw["B"][0]) / (math.sqrt(2) * u_cal), "",
    "with 1 % gain uncertainty per current channel")
rec("weak_gen_drop_pct", 100 * (1 - out["comm_weak_gen_avg_W"]["value"] / out["comm_gen_avg_W"]["value"]), "%")

json.dump({"numbers": out, "t_s": tr["t_s"], "P": P.tolist(), "Pfit": (K_fit * Ap).tolist(),
           "Pc": Pc.tolist(), "ecl": ecl.tolist(), "win": [win.start, win.stop]},
          open(OUT / "ch15_baseline_fit.json", "w"))
(OUT / "ch15_baseline_fit.log").write_text("\n".join(lines) + "\n")
