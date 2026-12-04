#!/usr/bin/env python3
"""S1 Chapter 4 -- factors of safety, margins and mass margins.

WE 4.1 ECSS-E-ST-32-10C Rev.2 Corr.1 factor chain (reproduces NUMBERS H6.1-H6.4)
WE 4.2 GEVS and NASA-STD-5001B comparison on one element
WE 4.3 rail-end bearing margin with the E-09 temper (7075-T7351) [typical values, ASSUMPTION]
WE 4.4 mass budget at CDR with D1 Table 8.4 margins; E-14 effect
Problems 1, 3, 4, 6, 7.
Run: python3 books/S1-spacecraft-structures/analysis/ch04_factor_chain.py
"""
from __future__ import annotations

from _s1common import G0, load, node_masses, save

res: dict = {}
KQ, KA, KP = 1.25, 1.0, 1.0


def ecss(KM, FOSY, FOSU, KLD=1.0, KP_=KP):
    A = KQ * KP_ * KM
    return {"KQ": KQ, "KP": KP_, "KM": KM, "DLL_factor": A, "yield": A * FOSY * KLD, "ult": A * FOSU * KLD}


chain = {
    "phaseB_test": ecss(1.2, 1.1, 1.25),
    "correlated_test": ecss(1.0, 1.1, 1.25),
    "phaseB_analysis_only": ecss(1.2, 1.25, 2.0),
    "correlated_analysis_only": ecss(1.0, 1.25, 2.0),
}
res["chain"] = chain
res["gevs"] = {"test_factor": 1.25, "yield": 1.25, "ult": 1.4, "ao_yield": 2.0, "ao_ult": 2.6}
res["nasa5001"] = {"test_factor": 1.2, "yield": 1.25, "ult": 1.4}
res["d1_teaching"] = {"yield": 1.25, "ult": 1.5}

# ---------------------------------------------------------------- WE 4.2 one element, 100 N limit
LL = 100.0
res["WE4_2"] = {
    "ECSS_phaseB": {"yield_N": LL * chain["phaseB_test"]["yield"], "ult_N": LL * chain["phaseB_test"]["ult"],
                    "test_N": LL * KQ},
    "ECSS_correlated": {"yield_N": LL * chain["correlated_test"]["yield"], "ult_N": LL * chain["correlated_test"]["ult"]},
    "GEVS": {"yield_N": LL * 1.25, "ult_N": LL * 1.4, "test_N": LL * 1.25},
    "NASA5001": {"yield_N": LL * 1.25, "ult_N": LL * 1.4, "test_N": LL * 1.2},
    "D1": {"yield_N": LL * 1.25, "ult_N": LL * 1.5},
    "ratio_ecssB_to_gevs_yield": chain["phaseB_test"]["yield"] / 1.25,
    "ratio_ecssB_to_gevs_ult": chain["phaseB_test"]["ult"] / 1.4,
    "test_margin_over_yield_ecss_B": KQ / chain["phaseB_test"]["yield"],
}

# ---------------------------------------------------------------- WE 4.3 rail-end bearing
prop = load("subsystems/prop.yaml")
m_wet = float(prop["sc_dry_mass_kg"]) + float(prop["propellant_mass_kg"])
F = m_wet * 10.0 * G0
A_end = 6.5e-3 ** 2
sig = F / 4 / A_end
sy, su = 435e6, 505e6        # [ASSUMPTION] typical 7075-T7351 (E-09); not an allowable
sy6, su6 = 503e6, 572e6      # typical 7075-T6 as used in NUMBERS H6.7
mos = {}
for lab, c in chain.items():
    mos[lab] = {"MoS_y": sy / (c["yield"] * sig) - 1, "MoS_u": su / (c["ult"] * sig) - 1}
res["WE4_3"] = {"F_N": F, "F_per_end_N": F / 4, "sigma_MPa": sig / 1e6, "MoS": mos,
                "MoS_y_T6_phaseB": sy6 / (chain["phaseB_test"]["yield"] * sig) - 1,
                "MoS_y_gevs": sy / (1.25 * sig) - 1, "MoS_u_gevs": su / (1.4 * sig) - 1,
                "sigma_allowable_at_MoS0_phaseB_y_MPa": sy / chain["phaseB_test"]["yield"] / 1e6}

# ---------------------------------------------------------------- WE 4.4 mass budget at CDR
nm = node_masses()
items = [  # name, CBE, maturity margin (D1 Table 8.4) [classification is an ASSUMPTION]
    ("Structure (frame, decks, harness, fasteners)", nm["structure"], 0.20),
    ("Body panels", sum(nm[k] for k in ("panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz")), 0.10),
    ("Solar wings (2)", nm["wing_py"] + nm["wing_my"], 0.05),
    ("Imager", nm["payload"], 0.05),
    ("Propulsion module (dry)", nm["prop_dry"], 0.10),
    ("AOCS suite", nm["aocs"], 0.05),
    ("Battery", nm["battery"], 0.05),
    ("OBC stack", nm["obc"], 0.05),
    ("TT&C", nm["ttc"], 0.05),
]
rows = [{"item": n, "cbe": c, "margin": m, "mev": c * (1 + m)} for n, c, m in items]
cbe = sum(r["cbe"] for r in rows)
mev = sum(r["mev"] for r in rows)
sys_m = 0.05
dry_pred = mev * (1 + sys_m)
m_prop = float(prop["propellant_mass_kg"])
res["WE4_4"] = {
    "rows": rows, "CBE_kg": cbe, "MEV_kg": mev, "equipment_margin_kg": mev - cbe,
    "system_margin_kg": mev * sys_m, "dry_predicted_kg": dry_pred, "wet_predicted_kg": dry_pred + m_prop,
    "config_dry_kg": 12.0, "unallocated_kg": 12.0 - cbe,
    "margins_needed_kg": dry_pred - cbe, "shortfall_vs_config_dry_kg": dry_pred - 12.0,
    "margin_to_6UXL_pct": 100 * (16.0 - (dry_pred + m_prop)) / 16.0,
    "margin_to_6U_pct": 100 * (14.0 - (dry_pred + m_prop)) / 14.0,
    "over_cds_kg": dry_pred + m_prop - 12.0,
}
# E-14 case: imager 1.26 kg
cbe14 = cbe + 0.16
mev14 = mev + 0.16 * 1.05
dry14 = mev14 * (1 + sys_m)
res["WE4_4"]["E14"] = {"CBE_kg": cbe14, "MEV_kg": mev14, "dry_predicted_kg": dry14,
                       "wet_predicted_kg": dry14 + m_prop,
                       "margin_to_6UXL_pct": 100 * (16.0 - dry14 - m_prop) / 16.0,
                       "config_wet_margin_6UXL_pct": 100 * (16.0 - 12.56) / 16.0}

res["checks"] = {
    "ecss_corr_over_gevs_yield": chain["correlated_test"]["yield"] / 1.25,
    "ecss_corr_over_gevs_ult": chain["correlated_test"]["ult"] / 1.4,
    "sigma_MoS0_over_actual": (sy / chain["phaseB_test"]["yield"]) / sig,
    "unallocated_share_of_margins_pct": 100 * (12.0 - cbe) / (dry_pred - cbe),
    "structure_maturity_margin_kg": rows[0]["mev"] - rows[0]["cbe"],
    "KQ_cubed": KQ ** 3,
    "imager_LL_N": 1.10 * 10 * G0,
    "imager_DLL_DYL_DUL_N": [1.10 * 10 * G0 * chain["phaseB_test"][k] for k in ("DLL_factor", "yield", "ult")],
    "imager_DUL_analysis_only_N": 1.10 * 10 * G0 * chain["phaseB_analysis_only"]["ult"],
    "imager_test_N": 1.10 * 10 * G0 * KQ,
    "dry_allocation_6UXL_kg": 16.0 - 0.400,
}
# ---------------------------------------------------------------- Problems
# P1: 400 N limit on a bonded insert, KLD 1.2; Phase B (KM 1.2), test-verified and analysis-only
# [teaching assumption: insert treated with the metallic FOS of Table 4-3 times KLD]
p1 = {}
for lab, (FY, FU) in {"test": (1.1, 1.25), "analysis_only": (1.25, 2.0)}.items():
    DLL = 400 * KQ * KP * 1.2
    p1[lab] = {"DLL_N": DLL, "DYL_N": DLL * FY * 1.2, "DUL_N": DLL * FU * 1.2}
res["P1"] = p1
# P3: analysis-only, metallic bracket: ECSS (KM 1.2) vs GEVS
res["P3"] = {"ecss_y": chain["phaseB_analysis_only"]["yield"], "ecss_u": chain["phaseB_analysis_only"]["ult"],
             "ecss_corr_y": chain["correlated_analysis_only"]["yield"], "ecss_corr_u": chain["correlated_analysis_only"]["ult"],
             "gevs_y": 2.0, "gevs_u": 2.6}
# P4: buckling, knock-down 0.65, FOSU 1.25, 1 kN limit compression
res["P4"] = {"on_limit_kN": 1.0 * 1.25 / 0.65,
             "with_phaseB_DLL_kN": 1.0 * KQ * KP * 1.2 * 1.25 / 0.65}
# P6: E-14 margin to 6UXL
res["P6"] = {"wet_kg": 12.56, "margin_pct": 100 * (16.0 - 12.56) / 16.0, "baseline_pct": 100 * 3.6 / 16.0}
# P7: frequency margin of stowed panel and box goal
res["P7"] = {"panel_47p6_vs_40": 47.6 / 40 - 1, "panel_47p6_vs_100": 47.6 / 100 - 1,
             "f_required_with_10pct_uncertainty_Hz": 40 / (1 - 0.10)}
# interaction example (Section 4.4.2): axial + bending ratios
Ra, Rb = 0.35, 0.40
res["interaction"] = {"Ra": Ra, "Rb": Rb, "MoS_linear": 1 / (Ra + Rb) - 1,
                      "Rs": 0.5, "Rt": 0.6, "MoS_quadratic": 1 / (0.5**2 + 0.6**2) ** 0.5 - 1}

if __name__ == "__main__":
    save("ch04_factor_chain", res)
    for k, v in chain.items():
        print(f"{k}: DLL x{v['DLL_factor']:.3f} yield x{v['yield']:.4f} ult x{v['ult']:.4f}")
    print("WE4.2", res["WE4_2"])
    w = res["WE4_3"]
    print(f"WE4.3 F {w['F_N']:.1f} N, per end {w['F_per_end_N']:.1f} N, sigma {w['sigma_MPa']:.3f} MPa; T6 MoS_y {w['MoS_y_T6_phaseB']:.1f}; gevs {w['MoS_y_gevs']:.1f}/{w['MoS_u_gevs']:.1f}")
    for k, v in w["MoS"].items():
        print(f"   {k}: MoS_y {v['MoS_y']:.1f} MoS_u {v['MoS_u']:.1f}")
    m = res["WE4_4"]
    for r in m["rows"]:
        print(f"   {r['item']:45s} {r['cbe']:.2f} {100*r['margin']:.0f}% {r['mev']:.3f}")
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items() if k not in ('rows', 'E14')})
    print("E14", {k: round(v, 3) for k, v in m["E14"].items()})
    print("checks", res["checks"])
    print("P1", p1); print("P3", res["P3"]); print("P4", res["P4"]); print("P6", res["P6"]); print("P7", res["P7"]); print("interaction", res["interaction"])
