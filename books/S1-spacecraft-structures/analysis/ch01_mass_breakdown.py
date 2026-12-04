#!/usr/bin/env python3
"""S1 Chapter 1 -- structural mass breakdown, load-path forces and parametric estimate.

WE 1.1  load path of the imager (axial 10 g, lateral 17 g; E-02) and of the whole spacecraft
WE 1.3  SpaceCDF parametric structure estimate vs the bottom-up E-08 breakdown
Problems 1, 4, 5.
Run: python3 books/S1-spacecraft-structures/analysis/ch01_mass_breakdown.py
"""
from __future__ import annotations

import math
import sys

import numpy as np

from _s1common import G0, REPO, load, node_masses, save

prop = load("subsystems/prop.yaml")
geom = load("geometry.yaml")
m_dry = float(prop["sc_dry_mass_kg"])
m_prop = float(prop["propellant_mass_kg"])
m_wet = m_dry + m_prop
nm = node_masses()
sum_nodes = sum(nm.values())
unalloc = m_dry - sum_nodes

res: dict = {}

# ---------------------------------------------------------------- mass breakdown (E-08)
e08 = {
    "frame_and_rails": 1.20, "decks_and_brackets": 0.80, "fasteners_inserts_standoffs": 0.35,
    "harness_and_connectors": 0.60, "hinges_hdrm_snubbers": 0.10, "balance_and_misc": 0.15,
}
res["E08"] = {"items": e08, "sum_kg": sum(e08.values()), "structure_node_kg": nm["structure"],
              "structure_fraction_of_dry_pct": 100 * nm["structure"] / m_dry,
              "primary_frame_fraction_pct": 100 * e08["frame_and_rails"] / m_dry}
groups = {
    "Structure node (E-08)": nm["structure"],
    "Body panels": sum(nm[k] for k in ("panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz")),
    "Solar wings": nm["wing_py"] + nm["wing_my"],
    "Payload (imager)": nm["payload"],
    "Propulsion (dry)": nm["prop_dry"],
    "AOCS": nm["aocs"], "Battery": nm["battery"], "OBC": nm["obc"], "TT&C": nm["ttc"],
    "Unallocated": unalloc,
}
res["dry_groups_kg"] = groups
res["dry_groups_sum_kg"] = sum(groups.values())
res["masses"] = {"dry": m_dry, "prop": m_prop, "wet": m_wet, "node_sum": sum_nodes, "unallocated": unalloc}

# ---------------------------------------------------------------- WE 1.3 parametric
sys.dont_write_bytecode = True  # do not leave __pycache__ in design/ or sim/ (reviewer change)
sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))
try:
    from spacecdf_common.physics.structures import estimate_structure_mass, launch_loads  # type: ignore
    r6 = estimate_structure_mass(12.0, "nano")
    r12 = estimate_structure_mass(24.0, "nano")
    par = {"source": "spacecdf_common.physics.structures (imported)",
           "frame": r6.primary_structure_mass_kg, "fasteners": r6.secondary_structure_mass_kg,
           "mechanisms": r6.mechanisms_mass_kg, "total": r6.structure_mass_kg,
           "fraction_pct": 100 * r6.structure_fraction, "f1_Hz": r6.first_natural_freq_hz,
           "total_12U_24kg": r12.structure_mass_kg, "frame_12U": r12.primary_structure_mass_kg,
           "fasteners_12U": r12.secondary_structure_mass_kg, "mech_12U": r12.mechanisms_mass_kg,
           "launch_loads_falcon9": launch_loads("falcon_9")}
except Exception as exc:  # formula fallback, same rule
    par = {"source": f"formula fallback ({exc})", "frame": 0.70, "fasteners": 0.36,
           "mechanisms": 0.08, "total": 1.14}
res["parametric"] = par
# like-for-like comparison: parametric covers frame + fasteners + mechanisms only
bu_like = e08["frame_and_rails"] + e08["fasteners_inserts_standoffs"] + e08["hinges_hdrm_snubbers"]
res["parametric"]["bottom_up_like_for_like_kg"] = bu_like
res["parametric"]["bottom_up_not_in_parametric_kg"] = nm["structure"] - bu_like
res["parametric"]["ratio_structure_node_to_parametric"] = nm["structure"] / par["total"]

# ---------------------------------------------------------------- WE 1.1 load path
n_ax, n_lat = 10.0, 17.0           # E-02 (RPUG Table 4-1)
m_img = nm["payload"]
F_img_ax = m_img * n_ax * G0
F_img_lat = m_img * n_lat * G0
k_y, k_u = 1.65, 1.875             # Phase B multipliers, NUMBERS H6.2
F_sc_ax = m_wet * n_ax * G0
F_sc_lat = m_wet * n_lat * G0
A_end = 6.5e-3 ** 2
res["WE1_1"] = {
    "imager_mass_kg": m_img, "F_axial_limit_N": F_img_ax, "F_lateral_limit_N": F_img_lat,
    "per_bolt_axial_limit_N": F_img_ax / 4, "per_bolt_lateral_limit_N": F_img_lat / 4,
    "F_axial_design_yield_N": k_y * F_img_ax, "F_lateral_design_yield_N": k_y * F_img_lat,
    "F_axial_design_ult_N": k_u * F_img_ax, "F_lateral_design_ult_N": k_u * F_img_lat,
    "imager_share_of_sc_axial_pct": 100 * m_img / m_wet,
    "sc_axial_limit_N": F_sc_ax, "sc_lateral_limit_N": F_sc_lat,
    "per_rail_end_axial_N": F_sc_ax / 4, "rail_end_stress_MPa": F_sc_ax / 4 / A_end / 1e6,
    "imager_cg_height_above_deck_mm": 176 / 2,
    "random3s_444N_over_lateral_limit": 444.0 / F_img_lat,
    "random3s_444N_over_lateral_ult": 444.0 / (k_u * F_img_lat),
}
# Problem 1: battery at 17 g lateral
m_bat = nm["battery"]
res["P1_battery_lateral_N"] = m_bat * n_lat * G0
res["P1_battery_lateral_per_bolt_N_4bolts"] = m_bat * n_lat * G0 / 4

# ---------------------------------------------------------------- CG (as H1b) and Problem 4 (E-14)
a_, b_, c_ = geom["bus"]["size_m"]


def layout(m_payload: float) -> dict:
    return {
        "structure": (3.20, (0, 0, 0)), "unallocated": (unalloc, (0, 0, 0)),
        "panel_px": (0.42, (a_ / 2, 0, 0)), "panel_mx": (0.42, (-a_ / 2, 0, 0)),
        "panel_py": (0.19, (0, b_ / 2, 0)), "panel_my": (0.19, (0, -b_ / 2, 0)),
        "panel_pz": (0.12, (0, 0, c_ / 2)), "panel_mz": (0.15, (0, 0, -c_ / 2)),
        "wing_py": (1.07, (0, b_ / 2 + 0.010, 0)), "wing_my": (1.07, (0, -b_ / 2 - 0.010, 0)),
        "payload": (m_payload, (0, 0, -0.183 + 0.176 / 2)),
        "prop_dry": (1.15, (0, 0, 0.052)), "propellant": (m_prop, (0, 0, 0.052)),
        "battery": (0.60, (0, -0.075, -0.090)), "obc": (0.35, (0, 0.075, -0.090)),
        "ttc": (0.30, (0, 0.075, 0.100)), "aocs": (0.90, (0, -0.075, 0.100)),
    }


def cg_of(lay: dict) -> tuple[float, np.ndarray]:
    M = sum(m for m, _ in lay.values())
    return M, np.sum([m * np.array(r) for m, r in lay.values()], axis=0) / M


M0, cg0 = cg_of(layout(1.10))
M1, cg1 = cg_of(layout(1.26))
lim = np.array([0.020, 0.045, 0.070])
res["CG"] = {
    "baseline_mass_kg": M0, "baseline_cg_mm": (1000 * cg0).round(2).tolist(),
    "E14_mass_kg": M1, "E14_cg_mm": (1000 * cg1).round(2).tolist(),
    "E14_within_cds": bool(np.all(np.abs(cg1) <= lim)),
    "E14_z_use_of_allowance_pct": 100 * abs(cg1[2]) / lim[2],
    "E14_margin_6UXL_pct": 100 * (16.0 - M1) / 16.0,
    "E14_margin_6U_pct": 100 * (14.0 - M1) / 14.0,
    "E14_share_of_unallocated_pct": 100 * 0.16 / unalloc,
}

if __name__ == "__main__":
    save("ch01_mass_breakdown", res)
    w = res["WE1_1"]
    print(f"dry {m_dry} wet {m_wet:.2f}; nodes {sum_nodes:.2f}; unallocated {unalloc:.2f}")
    print("dry groups:", {k: round(v, 2) for k, v in groups.items()}, "sum", round(res['dry_groups_sum_kg'], 3))
    print(f"structure fraction {res['E08']['structure_fraction_of_dry_pct']:.1f} %, frame {res['E08']['primary_frame_fraction_pct']:.1f} %")
    print("parametric:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in par.items()})
    print(f"WE1.1 imager axial {w['F_axial_limit_N']:.1f} N ({w['per_bolt_axial_limit_N']:.1f}/bolt), lateral {w['F_lateral_limit_N']:.1f} N ({w['per_bolt_lateral_limit_N']:.1f}/bolt)")
    print(f"   design yield ax {w['F_axial_design_yield_N']:.1f} lat {w['F_lateral_design_yield_N']:.1f}; ult ax {w['F_axial_design_ult_N']:.1f} lat {w['F_lateral_design_ult_N']:.1f}")
    print(f"   imager share {w['imager_share_of_sc_axial_pct']:.1f} %; s/c axial {w['sc_axial_limit_N']:.1f} N lateral {w['sc_lateral_limit_N']:.1f} N; rail end {w['per_rail_end_axial_N']:.1f} N {w['rail_end_stress_MPa']:.2f} MPa")
    print(f"   444 N / lateral limit {w['random3s_444N_over_lateral_limit']:.2f}; / lateral ult {w['random3s_444N_over_lateral_ult']:.2f}")
    print(f"P1 battery {res['P1_battery_lateral_N']:.1f} N ({res['P1_battery_lateral_per_bolt_N_4bolts']:.1f}/bolt)")
    print("CG:", res["CG"])
