#!/usr/bin/env python3
"""S3 ch. 7 -- numerical answers to the end-of-chapter problems."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = {}
A["P1_I_4S2P_A"] = 22.9 / 14.4
A["P1_I_8S1P_A"] = 22.9 / 28.8
A["P1_open_4S2P_Wh"] = 100 / 2
A["P1_3S_full_V"] = 3 * 4.2
A["P2_V"] = 7 * 4.2 - 0.7
A["P2_P_W"] = 0.7 * 22.9 / 28.8
I_bal = 0.005 * 3.5 / 730.0
A["P3_I_uA"] = 1e6 * I_bal
A["P3_s_per_orbit"] = I_bal * 94.49 * 60 / 0.050
A["P4_p_atm"] = 2.0 / 1.5
A["P5_authority_K"] = 8.0 / (0.175 + 0.05)
A["P5_min_sink_C"] = 5.0 - A["P5_authority_K"]
bms = 50e-6 * 6 * 730
A["P6_bms_Ah"] = bms
A["P6_bms_pct"] = 100 * bms / 3.5
A["P6_soc_end"] = 50 - 6 * 2 - A["P6_bms_pct"]
for k, v in A.items():
    print(f"{k:<18s} {v:.4g}")
json.dump(A, open(HERE / "out" / "ch07_problems.json", "w"), indent=1)
