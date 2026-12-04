#!/usr/bin/env python3
"""S3 ch. 14 -- WE14.4: solar-array-simulator (SAS) programme for a day-in-the-life test of
EOSAT-1 at the sizing case (3-year EOL, worst-generation beta), Fig. 14.4.

Each MPPT channel of EXT-S3-10 is replaced by one SAS channel: four wing strings of 18
cells (0.060 m2 each, the configured area share used in ch09), +X and -X (18 cells,
0.060 m2), +Y and -Y (9 cells, 0.030 m2), +Z (5 cells, 0.018 m2).

  channel power at the array terminals  P_ch(t) = K_EOL / eta_MPPT x A_ch x illum_ch(t)
      (the EPS under test supplies its own MPPT loss; harness and inherent losses stay in K)
  channel I-V shape  from ch05_cell_model at the channel temperature, EOL (EXT-S3-03 EOL
      voltage factor): Vmp = N Vmp_cell, Voc = N Voc_cell, Isc/Imp from the model,
      Imp = P_ch / Vmp.
Geometry: nominal attitude, sun in body axes (cos b sin phi, sin b, cos b cos phi), beta
-30.66 deg, eclipse fraction 0.35756 (H1, ch02); wings tracked (cos beta).
Temperature: the simulator thermal network's wing history on the worst-generation day
(out/ch08_det_vs_mppt.json, provisional S2 value, EXT-S3-07), used for every channel
[ASSUMPTION for the body faces, pending S2].
Second route: the orbit average of sum(P_ch) x eta_MPPT must equal the closed-form
generation 45.67 W (H3.2).
Outputs: out/ch14_ditl_profile.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch05_cell_model as cm
import ch02_geometry as g

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.6g} {unit} {note}"
    print(s)
    lines.append(s)


BETA = math.radians(-30.66)
F_ECL = 0.35756
T_ORB = 94.488 * 60
DT = 10.0
ETA = 0.97
K = g.K_EOL
CH = [("wing A1", 0.060, 18, None), ("wing A2", 0.060, 18, None), ("wing B1", 0.060, 18, None),
      ("wing B2", 0.060, 18, None), ("+X", 0.060, 18, (1, 0, 0)), ("-X", 0.060, 18, (-1, 0, 0)),
      ("+Y", 0.030, 9, (0, 1, 0)), ("-Y", 0.030, 9, (0, -1, 0)), ("+Z", 0.018, 5, (0, 0, 1))]

# temperature history aligned to eclipse exit
tr = json.loads((OUT / "ch08_det_vs_mppt.json").read_text())["trace"]
Tw = np.array(tr["Tw"]); lit = np.array(tr["lit"], float)
i_exit = next(i for i in range(1, len(lit)) if lit[i - 1] < 0.5 <= lit[i])
Tw = np.roll(Tw, -i_exit)

# cell parameters on a temperature grid (EOL)
grid = np.arange(-60.0, 75.0, 5.0)
tab = []
for T in grid:
    c = cm.cell_at(float(T), eol=True)
    vmp, imp, pmp = c.mpp()
    isc, voc = c.pts[0], c.pts[1]
    tab.append((vmp, imp, isc, voc))
tab = np.array(tab)


def cellp(T):
    return [np.interp(T, grid, tab[:, j]) for j in range(4)]


n = int(round(T_ORB / DT))
t = np.arange(n) * DT
phi_s = math.pi * (1 - F_ECL)
prof = {name: {"P": [], "Imp": [], "Vmp": [], "Isc": [], "Voc": []} for name, *_ in CH}
for k in range(n):
    phi = -phi_s + 2 * math.pi * t[k] / T_ORB
    if phi > math.pi:
        phi -= 2 * math.pi
    sunlit = abs(phi) < phi_s
    s = (math.cos(BETA) * math.sin(phi), math.sin(BETA), math.cos(BETA) * math.cos(phi))
    T = Tw[k % len(Tw)]
    vmp_c, imp_c, isc_c, voc_c = cellp(T)
    for name, area, ncell, nrm in CH:
        if not sunlit:
            ill = 0.0
        elif nrm is None:
            ill = math.cos(BETA)
        else:
            ill = max(0.0, nrm[0] * s[0] + nrm[1] * s[1] + nrm[2] * s[2])
        P = K / ETA * area * ill
        vmp = ncell * vmp_c
        imp = P / vmp
        prof[name]["P"].append(P); prof[name]["Vmp"].append(vmp); prof[name]["Imp"].append(imp)
        prof[name]["Isc"].append(imp * isc_c / imp_c); prof[name]["Voc"].append(ncell * voc_c if ill > 0 else 0.0)

P_tot = np.sum([prof[nm]["P"] for nm, *_ in CH], axis=0)
rec("sas_orbit_avg_terminals_W", P_tot.mean(), "W")
rec("delivered_orbit_avg_W", ETA * P_tot.mean(), "W", "x 0.97; closed form 45.67 W (H3.2)")
rec("closed_form_check_W", g.gen_closed(-30.66, F_ECL, K)["total"], "W")
rec("sas_peak_total_W", P_tot.max(), "W")
for nm, *_ in CH:
    pr = prof[nm]
    rec(f"ch_{nm.replace(' ', '_')}_Isc_max_A", max(pr["Isc"]), "A")
    rec(f"ch_{nm.replace(' ', '_')}_Voc_max_V", max(pr["Voc"]), "V")
    rec(f"ch_{nm.replace(' ', '_')}_Pmax_W", max(pr["P"]), "W")
rec("T_exit_C", Tw[0], "degC"); rec("T_max_C", Tw.max(), "degC")
wa = prof["wing A1"]
rec("wing_Vmp_exit_V", wa["Vmp"][0], "V", "cold, eclipse exit")
rec("wing_Vmp_hot_V", min(v for v, p in zip(wa["Vmp"], wa["P"]) if p > 0), "V")
rec("wing_Imp_exit_A", wa["Imp"][0], "A")
# SoC expectation for the DITL from the simulator's nominal worst-beta run (N11.5)
rec("expected_orbit_min_soc_pct", 86.86, "%", "power_budget nominal EOL worst beta (N11.5)")
# energy delivered per orbit, sunlit surplus over the nominal load
P_del = ETA * P_tot
sur = np.clip(P_del - 22.9, 0, None).sum() * DT / 3600
ecl_e = np.clip(22.9 - P_del, 0, None).sum() * DT / 3600
rec("sunlit_surplus_Wh", sur, "Wh"); rec("deficit_energy_Wh", ecl_e, "Wh", "load above generation")
rec("net_simple_Wh", (P_del.mean() - 22.9) * T_ORB / 3600, "Wh", "H6.1 35.9 Wh")

rec("ditl_24h_cycles", 86400 / T_ORB, "", "one per orbit")
rec("ditl_24h_cycles_share_pct", 100 * (86400 / T_ORB) / 16699, "%", "of the 3-year need (N6.23)")
json.dump({"numbers": out, "t_s": t.tolist(), "T_C": Tw[:n].tolist(),
           "profiles": {nm: prof[nm] for nm, *_ in CH}}, open(OUT / "ch14_ditl_profile.json", "w"))
(OUT / "ch14_ditl_profile.log").write_text("\n".join(lines) + "\n")
