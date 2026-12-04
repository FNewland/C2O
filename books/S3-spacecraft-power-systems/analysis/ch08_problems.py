#!/usr/bin/env python3
"""S3 ch. 8 -- numerical answers to the end-of-chapter problems."""
import json
import math
from pathlib import Path

import ch05_cell_model as cm

HERE = Path(__file__).resolve().parent
det = json.loads((HERE / "out" / "ch08_det_vs_mppt.json").read_text())["numbers"]
cosb = math.cos(math.radians(30.66))
A = {}
inc = 0.240 * 1361 * cosb
A["P1_shunt_W"] = 59.35 + 10 - 22.9
A["P1_incident_W"] = inc
A["P1_frac"] = A["P1_shunt_W"] / inc
c = cm.cell_at(-49.0, True)
c = cm.Cell(c.IL * cosb, c.I0, c.n, c.Rs, c.Rsh, c.T, c.pts)
vmp, imp, pmp = c.mpp()
i_det = c.current(33.15 / 18)
A["P2_det_I_A"] = i_det
A["P2_det_W"] = i_det * 32.4
A["P2_pmp18_W"] = 18 * pmp
A["P2_mppt_W"] = 0.97 * (18 * pmp - imp * 0.75)
A["P2_ratio"] = A["P2_mppt_W"] / A["P2_det_W"]
A["P3_low_V"] = 25.9 - 0.65
A["P4_buck_cells"] = math.ceil((16.8 / 0.95 + 0.75) / 2.057)
A["P4_boost_cells"] = math.floor(12.0 / 3.228)
for nm, v in (("buck", 37.02), ("boost", 14.40)):
    i = 18 / v
    A[f"P5_{nm}_I"] = i
    A[f"P5_{nm}_loss_W"] = i * i * 0.5
A["P5_ratio"] = A["P5_boost_loss_W"] / A["P5_buck_loss_W"]
c57 = cm.cell_at(57.0, True)
A["P6_14_Vmp_hotEOL"] = 14 * 2.057
A["P6_14_Voc_57C_EOL"] = 14 * c57.pts[1]
A["P6_E14_Wh"] = det["E_det14_EOL_Wh"]["value"]
A["P6_E16_Wh"] = det["E_det16_EOL_Wh"]["value"]
wA = [1.0, 5, 5, 3, 2, 4]
wB = [5.0, 4, 4, 4, 2, 3]
W = [0.35, 0.10, 0.10, 0.20, 0.15, 0.10]
A["P7_A"] = sum(a * b for a, b in zip(wA, W))
A["P7_B"] = sum(a * b for a, b in zip(wB, W))
tr = json.loads((HERE / "out" / "ch08_det_vs_mppt.json").read_text())
t = tr["trace"]
k0 = next(i for i, x in enumerate(t["mppt_EOL"]) if x > 0)
nb = tr["N_best"]["EOL"]
A["fig83_first_sunlit_mppt_W"] = t["mppt_EOL"][k0]
A["fig83_first_sunlit_det18_W"] = t["det18_EOL"][k0]
A["fig83_first_sunlit_detbest_scaled_W"] = t["det_best_EOL"][k0] * 18 / nb
A["fig83_gain_vs_det18"] = t["mppt_EOL"][k0] / t["det18_EOL"][k0] - 1
A["fig83_gain_vs_detbest"] = t["mppt_EOL"][k0] / (t["det_best_EOL"][k0] * 18 / nb) - 1
# time after eclipse exit at which the scaled 16-cell DET first exceeds MPPT
k1 = next(i for i in range(k0, len(t["mppt_EOL"])) if t["det_best_EOL"][i] * 18 / nb >= t["mppt_EOL"][i])
A["fig83_crossover_min"] = (k1 - k0) * 10 / 60
A["fig83_crossover_wing_T"] = t["Tw"][k1]
for k, v in A.items():
    print(f"{k:<20s} {v:.4g}")
json.dump(A, open(HERE / "out" / "ch08_problems.json", "w"), indent=1)
