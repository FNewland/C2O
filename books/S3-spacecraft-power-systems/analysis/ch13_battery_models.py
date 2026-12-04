#!/usr/bin/env python3
"""S3 ch. 13 -- WE13.2: three battery models driven by the same simulator power profile.

Profiles (out/ch13_sim_runs.json): 'nominal' (EOL, worst-generation day, 4 orbits) and
'worst' (power_budget 'worst' profile, protection and load shed disabled in memory so
the demanded load is unshed, 16 orbits).  The power offered to or taken from the
battery is P(t) = generation - load, as logged by the simulator.

  S  "energy bucket" -- a replica of eps_basic: SoC in Wh/100 Wh, linear OCV 24.0-33.6 V,
     series R 0.05 ohm, charge efficiency 0.94 on power, taper linear in SoC above 90 %.
     Validation: must reproduce the simulator's own SoC and voltage traces.
  E  equivalent circuit -- charge-based SoC (3.472 Ah), datasheet-anchored OCV of
     ch06_ocv_compare (8 cells), R0 0.32 ohm (EXT-S3-05), one RC pair 0.08 ohm / 300 s
     (as ch09_cccv) [ASSUMPTION], coulombic efficiency 1.0 [ASSUMPTION: resistive loss
     carried explicitly], CC 3.4 A / CV 33.6 V charge control.
  E0 the same ECM with R0 0.05 ohm and no RC pair (separates the OCV shape from the resistance).

Outputs per model: SoC minimum, end-of-eclipse terminal voltage, time to the 28.4 V
under-voltage flag on the worst profile.  Outputs: out/ch13_battery_models.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = HERE.parents[2]
runs = json.loads((OUT / "ch13_sim_runs.json").read_text())
ocvp = json.loads((OUT / "ch06_ocv_compare.json").read_text())["numbers"]
bat = yaml.safe_load((REPO / "sim/configs/eosat1/subsystems/eps.yaml").read_text())["battery"]
prot = yaml.safe_load((REPO / "sim/configs/eosat1/simulation.yaml").read_text())["eps"]["bus_protection"]
DT = runs["dt_s"]
T = runs["period_s"]
A, B, SG = ocvp["ocv_a"]["value"], ocvp["ocv_b"]["value"], ocvp["ocv_sigma"]["value"]
CAP_WH = bat["capacity_wh"]
CAP_AH = CAP_WH / bat["voltage_nom"]
V0, V1 = bat["soc_0_v"], bat["soc_100_v"]
UV = prot["uv_v"]
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v) if v is not None else None, "unit": unit, "note": note}
    s = f"{k:<44s} {('%.5g' % v) if v is not None else 'None'} {unit} {note}"
    print(s)
    lines.append(s)


def ocv_anch(s):
    s = min(1.0, max(0.0, s))
    return 8 * (4.2 - A * (1 - s) - B * (math.exp(-s / SG) - math.exp(-1 / SG)))


def model_s(p, soc0=90.0):
    """Replica of eps_basic's battery update (deterministic: no noise terms)."""
    soc = soc0
    out_soc, out_v = [], []
    for pn in p:
        net = pn
        if net > 0 and soc > bat["cv_taper_start_soc_pct"]:
            net *= max(0.0, (100 - soc) / (100 - bat["cv_taper_start_soc_pct"]))
        stored = net * bat["charge_efficiency"] if net > 0 else net / bat["discharge_efficiency"]
        soc = max(0.0, min(100.0, soc + stored / (CAP_WH * 3600) * 100 * DT))
        e = V0 + (V1 - V0) * soc / 100
        i = net / (e + 1e-6)
        out_soc.append(soc)
        out_v.append(e + i * bat["internal_r_ohm"])
    return np.array(out_soc), np.array(out_v)


def model_e(p, r0, r1, tau, soc0=90.0, v_cv=33.6, i_max=3.4, i_term=0.175):
    s = soc0 / 100
    v_rc = 0.0
    charging = True
    soc_tr, v_tr, i_tr = [], [], []
    for pn in p:
        e = ocv_anch(s)
        vt0 = e + v_rc
        if pn > 0:
            i_av = (-vt0 + math.sqrt(vt0 * vt0 + 4 * r0 * pn)) / (2 * r0)
            i_cv = max(0.0, (v_cv - vt0) / r0)
            if not charging and vt0 < v_cv - 0.2:
                charging = True
            i = min(i_av, i_max, i_cv) if charging else 0.0
            if charging and i_cv < i_term and i_cv <= min(i_av, i_max):
                charging, i = False, 0.0
        else:
            disc = vt0 * vt0 - 4 * r0 * (-pn)
            i = -(vt0 - math.sqrt(max(disc, 0.0))) / (2 * r0)
        if tau > 0:
            v_rc += DT * (i * r1 - v_rc) / tau
        vt = e + v_rc + i * r0
        s = min(1.0, max(0.0, s + i * DT / 3600 / CAP_AH))
        soc_tr.append(100 * s)
        v_tr.append(vt)
        i_tr.append(i)
    return np.array(soc_tr), np.array(v_tr), np.array(i_tr)


res = {}
for prof in ("nominal", "worst"):
    tr = runs[prof]["trace"]
    p = np.array(tr["gen"]) - np.array(tr["cons"])
    ecl = np.array(tr["ecl"])
    t = np.array(tr["t_s"])
    sim_soc = np.array(tr["soc"])
    sim_v = np.array(tr["vbat"])
    soc0 = 90.0
    s_soc, s_v = model_s(p, soc0)
    e_soc, e_v, e_i = model_e(p, 0.32, 0.08, 300.0, soc0)
    z_soc, z_v, _ = model_e(p, 0.05, 0.0, 0.0, soc0)
    res[prof] = {"t_s": t.tolist(), "ecl": ecl.tolist(), "p": p.tolist(),
                 "sim_soc": sim_soc.tolist(), "sim_v": sim_v.tolist(),
                 "S_soc": s_soc.tolist(), "S_v": s_v.tolist(),
                 "E_soc": e_soc.tolist(), "E_v": e_v.tolist(),
                 "E0_soc": z_soc.tolist(), "E0_v": z_v.tolist()}
    rec(f"{prof}_replica_soc_maxabs", np.max(np.abs(s_soc - sim_soc)), "points", "S vs simulator")
    rec(f"{prof}_replica_v_rms", np.sqrt(np.mean((s_v - sim_v) ** 2)), "V", "S vs simulator (sim noise 0.02 V)")
    if prof == "nominal":
        # orbit-by-orbit minima, skip the first orbit
        n_orb = int(round(len(t) * DT / T))
        mins = {}
        for name, arr in (("sim", sim_soc), ("S", s_soc), ("E", e_soc), ("E0", z_soc)):
            mm = [arr[int(k * T / DT):int((k + 1) * T / DT)].min() for k in range(1, n_orb)]
            mins[name] = mm
        rec("nominal_orbit_min_sim_last", mins["sim"][-1], "%")
        rec("nominal_orbit_min_S_last", mins["S"][-1], "%")
        rec("nominal_orbit_min_E_last", mins["E"][-1], "%")
        rec("nominal_orbit_min_E0_last", mins["E0"][-1], "%")
        rec("nominal_replica_orbit_min_diff_max", max(abs(a - b) for a, b in zip(mins["S"], mins["sim"])), "points",
            "TOOLS benchmark 2.2-5 (<1 %)")
        # end of the last full eclipse: last index where ecl==1 before a 0
        idx = [i for i in range(1, len(ecl)) if ecl[i - 1] == 1 and ecl[i] == 0]
        ie = idx[-1] - 1
        rec("nominal_eclipse_end_t_s", t[ie], "s")
        rec("nominal_eclipse_end_v_sim", sim_v[ie], "V")
        rec("nominal_eclipse_end_v_S", s_v[ie], "V")
        rec("nominal_eclipse_end_v_E", e_v[ie], "V")
        rec("nominal_eclipse_end_v_E0", z_v[ie], "V")
        rec("nominal_eclipse_end_soc_S", s_soc[ie], "%")
        rec("nominal_eclipse_end_soc_E", e_soc[ie], "%")
        # swing during that eclipse
        i0 = max(i for i in range(1, ie) if ecl[i - 1] == 0 and ecl[i] == 1)
        rec("nominal_eclipse_swing_S", s_soc[i0 - 1] - s_soc[ie], "points")
        rec("nominal_eclipse_swing_E", e_soc[i0 - 1] - e_soc[ie], "points")
        rec("nominal_eclipse_mean_discharge_W", -np.mean(p[i0:ie + 1]), "W")
        rec("nominal_eclipse_mean_current_E", -np.mean(e_i[i0:ie + 1]), "A")
        # resistive heat per orbit in E (I^2 R0 + RC branch approximated by I^2 R1 steady)
        last = slice(int((n_orb - 1) * T / DT), int(n_orb * T / DT))
        rec("nominal_E_I2R0_orbit_avg_W", np.mean(e_i[last] ** 2 * 0.32), "W")
    else:
        for name, v in (("sim", sim_v), ("S", s_v), ("E", e_v), ("E0", z_v)):
            hit = np.argmax(v < UV) if np.any(v < UV) else None
            th = t[hit] / 3600 if hit is not None else None
            rec(f"worst_t_UV_{name}_h", th, "h", "first loaded voltage below 28.4 V")
            if hit is not None:
                socs = {"sim": sim_soc, "S": s_soc, "E": e_soc, "E0": z_soc}[name]
                rec(f"worst_soc_at_UV_{name}", socs[hit], "%")
                rec(f"worst_ecl_at_UV_{name}", ecl[hit], "")
        hitS = int(np.argmax(s_v < UV))
        msk = (ecl[:hitS] == 1)
        rec("worst_eclipse_mean_dV_E0_minus_E", np.mean(z_v[:hitS][msk] - e_v[:hitS][msk]), "V", "eclipses before S reaches the flag")
        rec("worst_eclipse_mean_dV_E0_minus_S", np.mean(z_v[:hitS][msk] - s_v[:hitS][msk]), "V")
        rec("worst_mean_net_W", np.mean(p), "W", "unshed demand, whole run")
        rec("worst_mean_eclipse_discharge_W", -np.mean(p[ecl == 1]), "W")

(OUT / "ch13_battery_models.json").write_text(json.dumps({"numbers": out, "traces": res}))
(OUT / "ch13_battery_models.log").write_text("\n".join(lines) + "\n")
