#!/usr/bin/env python3
"""L2 Chapter 3 -- derived ratios quoted in the text, computed from ch03_lifetime.out.json
(so the 5-minute ensemble need not be rerun). Prints and writes ch03_text_values.out.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "ch03_lifetime.out.json").read_text())
L5, L4, L7 = d["L5"], d["L4"], d["L7"]
t = L5["targets_prop_yaml"]
out = {
    "msis_vs_config_pct": {
        "natural_F140": round(100 * (L5["natural_F140_yr"] / t["natural_F140"] - 1), 1),
        "natural_F70": round(100 * (L5["natural_F70_yr"] / t["natural_F70"] - 1), 1),
        "disposal_F70": round(100 * (L5["disposal_F70_yr"] / t["disposal_F70"] - 1), 1)},
    "ram_face_lifetime_reduction_pct": round(100 * (1 - L4["bus_ram_face_0.0827"]["mean_yr"] / L4["config_0.07"]["mean_yr"]), 1),
    "margin_eom2028_nominal_pct": round(100 * (5 - L7["eom2028_B77.9_disposal_weak_nom_strong"][1]) / 5, 1),
    "margin_p50_pct": round(100 * (5 - L7["disposal"]["p50"]) / 5, 1),
    "density_drop_for_5yr_pct": round(100 * (1 - 4.17 / 5.0), 1),
}
(HERE / "ch03_text_values.out.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
