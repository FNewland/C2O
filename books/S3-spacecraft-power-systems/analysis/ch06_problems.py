#!/usr/bin/env python3
"""S3 ch. 6 -- numerical answers to the end-of-chapter problems."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
oc = json.loads((HERE / "out" / "ch06_ocv_compare.json").read_text())["numbers"]
cl = json.loads((HERE / "out" / "ch06_cycle_life.json").read_text())
cf = json.loads((HERE / "out" / "ch06_cell_fit.json").read_text())["numbers"]
A = {}
A["P1_cell_Wh"] = 3.5 * 3.6
A["P1_cell_0_to_4p0_Wh"] = oc["energy_0_to_4p0_cell_Wh"]["value"]
A["P1_mean_V"] = oc["mean_ocv_0_to_4p0_V"]["value"]
A["P2_R0_mohm"] = 1e3 * 0.12 / 1.5
A["P2_R1_mohm"] = 1e3 * 0.04 / (1.5 * (1 - math.exp(-2)))
for tag, R in (("lo", cf["gs_R_lo_cell_ohm"]["value"]), ("hi", cf["gs_R_hi_cell_ohm"]["value"])):
    A[f"P3_cell_W_{tag}"] = 3.5 ** 2 * R
    A[f"P3_pack_W_{tag}"] = 8 * 3.5 ** 2 * R
A["P4_h"] = 0.2 * 3.5 / (0.1 * 3.5)
A["P5_calendar"] = 0.02 * math.sqrt(3)
A["P5_left_pts"] = 20 - 100 * A["P5_calendar"]
d5 = cl["dod_allow_NMC_5yr"]["value"]
A["P6_dod"] = d5
A["P6_E_Wh"] = 13.34 / d5
e40 = oc["energy_0_to_4p0_pack_Wh"]["value"]
A["P7_stored_Wh"] = e40
A["P7_dod"] = 13.34 / e40
A["P7_N"] = 618 * A["P7_dod"] ** -1.88
A["P7_ratio"] = A["P7_N"] / cl["required_3yr"]["value"]
A["P8_series"] = round(28.8 / 3.2)
A["P8_N_LFP"] = cl["N_LFP_at_dod"]["value"]
A["P8_par_exact"] = 100 / (9 * 3.2 * 1.5)
A["P8_par"] = math.ceil(A["P8_par_exact"])
A["P8_cells"] = 9 * A["P8_par"]
A["P8_Wh"] = 9 * 3.2 * 1.5 * A["P8_par"]
for k, v in A.items():
    print(f"{k:<20s} {v:.4g}")
json.dump(A, open(HERE / "out" / "ch06_problems.json", "w"), indent=1)
