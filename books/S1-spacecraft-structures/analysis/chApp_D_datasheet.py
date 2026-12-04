#!/usr/bin/env python3
"""S1 Appendix D -- EOSAT-1 structural data sheet, assembled from the chapter scripts' outputs and the configuration.
Writes analysis/out/chApp_D.json with every value the appendix prints (reads JSON only; runs nothing)."""
from __future__ import annotations
import json
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"; CFG = HERE.parents[2] / "sim/configs/eosat1"
J = lambda n: json.loads((OUT / f"{n}.json").read_text()) if (OUT / f"{n}.json").exists() else {}
prop = yaml.safe_load(open(CFG / "subsystems/prop.yaml")); geom = yaml.safe_load(open(CFG / "geometry.yaml"))
b0, c1, c8, c10, c11s, c11b, c11t, c12m, c12t, c13, c14m = (J(n) for n in (
    "00_baseline_check", "ch01_mass_breakdown", "ch08_dynamics", "ch10_eosat1_fe", "ch11_spring_sizing", "ch11_burnwire",
    "ch11_tipoff", "ch12_mass_properties", "ch12_tank", "ch13_test_levels", "ch14_final_margins"))
d = {
    "envelope_m": geom["bus"]["size_m"], "m_dry": prop["sc_dry_mass_kg"], "m_prop": prop["propellant_mass_kg"],
    "E08": c1.get("E08", {}).get("items"), "unallocated": b0["H"]["H1"]["tcs_unallocated_kg"],
    "cg_wet_mm": c12m.get("cg_wet_mm"), "cg_dry_mm": c12m.get("cg_dry_mm"),
    "I_stowed_unit": [c12m["I_dry_stowed"][i][i] for i in range(3)], "I_deployed": [c12m["I_dry_deployed"][i][i] for i in range(3)],
    "grms": c13.get("grms"), "H6": b0["H"]["H6"]["ecss"],
    "f_ch8_x": [m["f"] for m in c8["WE8.1"]["models"]["x"]["modes"][:3]], "f_ch8_y": [m["f"] for m in c8["WE8.1"]["models"]["y"]["modes"][:3]],
    "f_wing_stowed": c8["WE8.1"]["f_wing"], "f_prop": c8["WE8.1"]["f_prop"], "f_deployed_wing": c8["WE8.4"]["f"][0],
    "alloc": c8.get("WE8.3"),
    "f_fe_first": c10.get("modal_A", {}).get("f", [None])[0] if c10 else None,
    "tank": {k: c12t.get(k) for k in ("MDP_bar", "proof_bar", "burst_bar", "line_burst_bar")},
    "spring_motorisation_min": {k: c11s.get(k, {}).get("motorisation_margin_min") for k in ("inner", "outer")},
    "tie_line_MoS": c11b.get("part_a", {}).get("MoS_line"), "burnwire_t_cut_s": c11b.get("lumped", {}).get("t_cut_s"),
    "tipoff_detumble_s": {"10dps": c11t.get("w10", {}).get("t_scaled_eff_s"), "14dps": c11t.get("w14", {}).get("t_scaled_eff_s")},
    "min_margin_correlated": min((r["MoS_correlated"], r["element"]) for r in c14m.get("rows", [])) if c14m else None,
}
OUT.joinpath("chApp_D.json").write_text(json.dumps(d, indent=2, default=float))
print(json.dumps(d, indent=1, default=float))
