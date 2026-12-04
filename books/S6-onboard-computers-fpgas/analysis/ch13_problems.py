#!/usr/bin/env python3
"""S6 Ch 13 -- answers to the end-of-chapter problems (writes results_ch13_problems.json)."""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "results_ch13_derating.json").read_text())
A = {}
A["13.1_Tj"] = 70 + 1.5 * (4 + 12); A["13.1_margin"] = 110 - A["13.1_Tj"]
I = d["optB_board_input_W"] / 24.0
A["13.2_I"] = I; A["13.2_stress"] = I / 3.0
r_in, t = 0.15e-3, 25e-6
area = math.pi * ((r_in + t) ** 2 - r_in ** 2)
A["13.3_area_mm2"] = area * 1e6
A["13.3_R_mohm"] = 1.72e-8 * 1.6e-3 / area * 1e3
A["13.3_drop_mV"] = 0.694 * A["13.3_R_mohm"]
A["13.5_t_s"] = 50e-12 * 500 / 1e-13; A["13.5_t_days"] = A["13.5_t_s"] / 86400
A["13.5_R_ohm"] = 1 / 1e-13
A["13.6_V"] = 20e-9 * 2 / 1e-6
lt = 2014.904 * 1e-9 * 3 * 8766
A["13.7_R_pair"] = math.exp(-lt) * (1 + (1 - math.exp(-0.1 * lt)) / 0.1)
A["13.8_power_shift_W"] = d["optA_board_input_W"] - d["optB_board_input_W"]
(HERE / "results_ch13_problems.json").write_text(json.dumps(A, indent=1))
print(json.dumps(A, indent=1))
