#!/usr/bin/env python3
"""D3 Chapter 15 problem answers and text-support values (writes ch15_problems.out.json)."""
import json, math
import numpy as np
import ch13_orbitlib as L
import ch15_mmod as M

o = json.loads((L.HERE / "ch15_mmod.out.json").read_text())
out = {}
out["P15_1_wing_gt0p1mm"] = o["wing_impacts_gt0.1mm"]
out["P15_2_t_PNP99_mm"] = o["t_for_PNP_0p99_mm"]
f15 = o["by_thickness"]["1.5"]["faces"]
out["P15_3_ram_debris"] = f15["+X"]["debris"]; out["P15_3_ram_met"] = f15["+X"]["met"]
out["P15_3_wake_met"] = f15["-X"]["met"]
# 800 km comparison: debris flux ratio at the 1.5 mm perforation size and meteoroid focusing
S = o["S_13month_f107"]
dc = M.d_crit(0.15, M.V_DEB, 1.0, M.RHO_DEB)
out["P15_4_debris_ratio_800_over_506"] = float(M.nasa90(dc, h=800.0, S=S) / M.nasa90(dc, h=M.H, S=S))
G8, xi8, _ = M.focus_and_shield(800.0)
out["P15_4_met_ratio_800_over_506"] = (G8 * xi8) / (o["G_focus"] * o["xi_mean"])
out["P15_5_P_ge1cm"] = o["P_impact_debris_ge1cm_2yr"]; out["P15_5_P_ge10cm"] = o["P_impact_debris_ge10cm_2yr"]
out["P15_6_dc_1mm_debris_mm"] = o["by_thickness"]["1"]["dcrit_debris_normal_mm"]
out["P15_7_P_ge1mm"] = o["P_impact_debris_ge0.1cm_2yr"]
# text support: share of perforations by debris at 1.5 mm, ram share
tot = o["by_thickness"]["1.5"]["N_total"]
deb = sum(v["debris"] for v in f15.values())
out["T15_debris_share_1p5"] = deb / tot
out["T15_ram_share_1p5"] = (f15["+X"]["debris"] + f15["+X"]["met"]) / tot
out["T15_N_1p5"] = tot; out["T15_PNP_1p5"] = o["by_thickness"]["1.5"]["PNP"]
out["T15_PNP_2p5"] = o["by_thickness"]["2.5"]["PNP"]; out["T15_PNP_1"] = o["by_thickness"]["1"]["PNP"]
out["T15_mass_2p5mm_skin_kg"] = 2700 * 0.0025 * 2 * (0.0827 + 0.0366 + 0.0226)
out["T15_mass_ram_extra_1mm_kg"] = 2700 * 0.001 * 0.0827
# PNP if only the ram face were thickened from 1.5 to 2.5 mm
f25 = o["by_thickness"]["2.5"]["faces"]
N_mix = tot - (f15["+X"]["debris"] + f15["+X"]["met"]) + (f25["+X"]["debris"] + f25["+X"]["met"])
out["T15_PNP_ram2p5_rest1p5"] = math.exp(-N_mix)
out["T15_met_mass_at_dc1p5_g"] = float(M.met_mass_from_d(o["by_thickness"]["1.5"]["dcrit_met_normal_mm"] / 10)[0])
L.write_json(out, L.HERE / "ch15_problems.out.json")
for k, v in out.items():
    print(k, v)
