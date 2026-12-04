#!/usr/bin/env python3
"""Ch 15 - numerical answers to problems 15.1-15.6."""
import json, math
from pathlib import Path
H = Path(__file__).resolve().parent
pfd = json.loads((H/"ch15_pfd.json").read_text()); ops = json.loads((H/"ch15_ops_dataset.json").read_text())
out = {}
out["p1_uhf_pfd_nadir"] = pfd["uhf_pfd_nadir_dbw_m2"]
bw = {"SAFE": 3.11, "LOW": 49.76, "HIGH": 99.51}
def code(khz):
    s = f"{khz:.3g}"
    if "." in s: a, b = s.split("."); return f"{a}K{b}"
    return f"{s}K"
out["p2_bandwidth_codes"] = {k: code(v) for k, v in bw.items()}
out["p3_lna_zenith_dbm"] = ops["lna_input_dbm"]["90.0"]
out["p3_isotropic_equiv_of_minus105_at_lna"] = -105.0 - ops["dish9_gain_dbi"]
out["p3_rssi_max_dbm"] = ops["rssi"]["90.0"]
out["p4_stowed"] = ops["stowed_margin_troll_5deg"]
out["p5_high_troll_30_computed"] = ops["margins"]["Troll"]["HIGH"]["30.0"]
out["p5_com006"] = 38.0; out["p5_diff"] = 38.0 - ops["margins"]["Troll"]["HIGH"]["30.0"]
out["p6_safe_backoff_db"] = pfd["rungs"]["SAFE"]["excess_worst_db"]
out["p6_safe_cap_mW"] = pfd["rungs"]["SAFE"]["cap_rf_mW"]
out["p6_margin_left_db"] = pfd["margin_left_troll5"]["SAFE"]
print(json.dumps(out, indent=1)); (H/"ch15_problems.json").write_text(json.dumps(out, indent=1))
