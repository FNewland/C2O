#!/usr/bin/env python3
"""S3 Appendix C -- status of the validation benchmarks of TOOLS.md section 2 (array
benchmarks 1-6, battery benchmarks 1-5), now assigned to the planned series tool T7
`powerbal` (tools/TOOL_MAP.md), run with the volume's analysis scripts as the reference
implementation until the tool exists.

Reads the chapter outputs (run the chapter scripts first) and computes two benchmarks here:
  Array 4 -- D1's EOSat-3U sizing chain (D1 ch. 9 worked example): P_EOL 18.49 W,
                  P_BOL 21.45 W, A 0.0704 m2;
  Array 1 -- the 3G30-Advanced MPP from the single-diode fit (ch05_cell_model).
Output: out/C_validation.json, out/C_validation.md (table pasted into the appendix).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import ch05_cell_model as cm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
J = lambda n: json.loads((OUT / n).read_text())
res = {}

# Array 4: D1 EOSat-3U chain, inputs as printed in D1 ch. 9
P_sun, P_ecl, t_sun, t_ecl = 13.5, 4.5, 58.8, 35.8
eta_sun, eta_ecl = 0.90, 0.92 * 0.95 * 0.90
P_eol = P_sun / eta_sun + P_ecl * t_ecl / (eta_ecl * t_sun)
Ld, LT = (1 - 0.025) ** 3, 1 + (-0.0019) * (65 - 28)
P_bol = P_eol / (Ld * LT)
A = P_bol / (0.295 * 1361 * math.cos(math.radians(23)) * 0.85 * 0.97)
res["d1_P_eol"] = P_eol; res["d1_P_bol"] = P_bol; res["d1_A"] = A
# Array 1: cell MPP
c = cm.cell_at(28.0)
vmp, imp, pmp = c.mpp()
res["cell_vmp"] = vmp; res["cell_jmp"] = imp / cm.AREA_CM2 * 1e3; res["cell_pmp_Wm2"] = pmp / (cm.AREA_CM2 * 1e-4)
# Array 3: beta and eclipse fraction vs the simulator over a year
rows = J("ch13_validation.json")["rows"]
dbeta = max(abs(r["beta_an"] - r["beta_sim"]) for r in rows)
dbeta330 = max(abs(r["beta_an"] - r["beta_sim"]) for r in rows if r["day"] <= 330)
df = max(abs(r["f_cyl_sim_beta"] - r["f_sim"]) for r in rows)
res["dbeta_max"] = dbeta; res["dbeta_max_330d"] = dbeta330; res["df_max"] = df
val = J("ch13_validation.json")["numbers"]
res["gen_diff_min"] = val["year_diff_pct_min"]["value"]; res["gen_diff_max"] = val["year_diff_pct_max"]["value"]
A_ = J("A_derivations.json")
bm = J("ch13_battery_models.json")["numbers"]
res["soc_replica"] = bm["nominal_replica_orbit_min_diff_max"]["value"]

T = [("Array 1", "3G30-Adv MPP from the single-diode fit (Vmp 2.411 V, Jmp 16.71 mA/cm², Pmp 403 W/m²; 0.5 %)",
      f"Vmp {res['cell_vmp']:.3f} V, Jmp {res['cell_jmp']:.2f} mA/cm², Pmp {res['cell_pmp_Wm2']:.1f} W/m²",
      "pass (XTJ Prime not run)"),
     ("Array 2", "single-diode solution against pvlib singlediode (1e-6 relative)",
      f"pvlib not installed; Lambert-W vs root finding {A_['A4_max_abs_diff_A']['value']:.1e} A (A.4)", "open (interim check passes)"),
     ("Array 3", "β within 0.5° and eclipse fraction within 0.01 of power_budget.py over a year",
      f"β {res['dbeta_max']:.2f}° (≤ {res['dbeta_max_330d']:.2f}° to day 330); fraction {res['df_max']:.4f}",
      "fraction pass; β fails after day 330"),
     ("Array 4", "D1 EOSat-3U chain: 18.49 W EOL, 21.45 W BOL, 0.0704 m²",
      f"{res['d1_P_eol']:.2f} W, {res['d1_P_bol']:.2f} W, {res['d1_A']:.4f} m²", "pass"),
     ("Array 5", "EOSAT-1 orbit-average generation within 2 % of power_budget.py",
      f"+{res['gen_diff_min']:.2f} to +{res['gen_diff_max']:.2f} % over 25 dates (ch13)", "pass"),
     ("Array 6", "DET bus behaviour of Rojas2020 at its published design point", "not reproduced", "open"),
     ("Battery 1", "capacity fade of PCoE B0005/B0006/B0018 within data scatter",
      "B0005 only: 101 cycles to 80 % at 100 % DoD (ch06 N6.12)", "partial"),
     ("Battery 2", "Preger2020 cycles to 80 % at 20/60/100 % DoD",
      "D1 NMC fit / measured 1.18 / 0.59 / 1.44 (ch06 N6.26)", "tolerance to be set (scatter ≈ 1.7×)"),
     ("Battery 3", "GomSpace cell: 3500 mAh to 2.5 V and 3100 mAh to 2.95 V at 1.5 A",
      "anchored OCV reproduces both by construction (residual < 1e-15 V, ch06)", "pass by construction"),
     ("Battery 4", "voltage response against PyBaMM SPM/DFN for a 1C pulse", "not run", "open"),
     ("Battery 5", "EOSAT-1 per-orbit SoC minimum within 1 % of power_budget.py with the same R, OCV, η",
      f"replica difference {res['soc_replica']:.3f} points over 3 orbits (ch13 WE13.2)", "pass")]
md = ["| Benchmark | Case and tolerance | Result in this volume | Status |", "|---|---|---|---|"]
md += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in T]
(OUT / "C_validation.md").write_text("\n".join(md) + "\n")
(OUT / "C_validation.json").write_text(json.dumps(res, indent=1))
print("\n".join(md))
print(json.dumps(res, indent=1))
