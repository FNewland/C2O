#!/usr/bin/env python3
"""S3 ch. 5 -- numerical answers to the end-of-chapter problems."""
import json
import math
from pathlib import Path

import ch05_cell_model as cm

HERE = Path(__file__).resolve().parent
sd = json.loads((HERE / "out" / "ch05_string_design.json").read_text())["numbers"]
ls = json.loads((HERE / "out" / "ch05_string_loss_sada.json").read_text())
inv = json.loads((HERE / "out" / "ch05_inverse_sizing.json").read_text())
vmp_eol = sd["cell_Vmp_65_EOL"]["value"]
voc_cold = sd["cell_Voc_m60"]["value"]
SIG = 5.670374e-8
K_EOL = 267.2
b, f, T = 30.66, 0.3576, 94.49
A = {}
v_need = 16.8 / 0.95 + 0.75
A["P1_v_need"] = v_need
A["P1_cells"] = math.ceil(v_need / vmp_eol)
A["P1_voc_cold"] = A["P1_cells"] * voc_cold
A["P2_Wh"] = 0.67 * 0.511 * 20 / 60
s = 2 * 0.85 * SIG * cm.AREA_CM2 * 1e-4
A["P3_T_diss_K"] = (5.15 / s) ** 0.25
q_sun = 0.91 * 0.5 * 1361 * cm.AREA_CM2 * 1e-4
A["P3_q_sun_W"] = q_sun
A["P3_T_tot_K"] = ((5.15 + q_sun) / s) ** 0.25
A["P4_body_W"] = ls["gen_body_only_EOL"]["value"]
A["P4_frac"] = A["P4_body_W"] / 22.9
A["P5_rate_deg_s"] = 360 / (92.6 * 60)
A["P5_unwind_s"] = 360 / 1.0
load = 22.9 + 0.2 * 50
psa = load * (1 + f / (0.94 * (1 - f)))
body_sun = inv["body_sun_avg_worst_beta_nominal"]["value"]
A["P6_load"] = load
A["P6_PSA"] = psa
A["P6_area"] = (psa - body_sun) / (K_EOL * math.cos(math.radians(b)))
m_flex = 0.143 * 1.0 + 0.3
A["P7_mass"] = m_flex
A["P7_W_per_kg"] = 0.120 * K_EOL / m_flex
A["P8_myface_W"] = K_EOL * 0.030 * math.sin(math.radians(b)) * (1 - f)
A["P8_loss_W"] = A["P8_myface_W"] / 2
for k, v in A.items():
    print(f"{k:<16s} {v:.4g}")
json.dump(A, open(HERE / "out" / "ch05_problems.json", "w"), indent=1)
