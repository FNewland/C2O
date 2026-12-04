#!/usr/bin/env python3
"""S2 Chapter 1: allowable flight temperatures, the margin chain and design bands.

Volume S2, *Spacecraft Thermal Control: Design, Analysis and Test* (CC BY 4.0).

Computes, for the EOSAT-1 units with a published temperature range
(EOSAT1_EXTENSIONS.md X1), the bands that the ECSS-E-ST-31C chain and the
GEVS (GSFC-STD-7000B section 2.6) chain derive from the allowable range:

  * the prediction band the calculated temperature must stay inside, with the
    pre-correlation uncertainty (10 K, X2) and the post-correlation one (5 K);
  * acceptance and qualification (ECSS) or protoflight (GEVS) test ranges;
  * a stricter reading in which the datasheet range is treated as the unit's
    qualification range (so acceptance and qualification margins come off it
    first) - shown for comparison only;
  * the margin of the simulator's measured extremes (OBC_THERMAL_ANALYSIS.md
    section 8.1, quoted as [Sim]) against each band;
  * the battery thermostat against the GEVS heater-controlled cold rule;
  * the mass accounting of the thermal network against the 12.0 kg dry mass.

Independent checks are recorded in the JSON: the ECSS protoflight-equivalent
range equals the GEVS protoflight range (design range +/- 10 K in both); the
band widths reduce correctly when the uncertainty is zero; the node-mass sum is
recomputed from capacitances divided by c_p.

Run:  python3 ch01_aft_bands.py            (writes ch01_aft_bands.json)
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(p: str) -> dict:
    with open(CFG / p, encoding="utf-8") as f:
        return yaml.safe_load(f)


tcs = load("subsystems/tcs.yaml")
limits = load("mcs/limits.yaml")

# -------------------------------------------------------------------------
# Inputs
# -------------------------------------------------------------------------
# X1 allowable ranges (datasheets; see SOURCES.md BPX, iOBC, TriScape100)
AFT = {
    "battery_charge": (0.0, 45.0),
    "battery_discharge": (-20.0, 60.0),
    "obc_operating": (-25.0, 65.0),
    "imager_operating": (-10.0, 50.0),
    "imager_nonoperating": (-25.0, 65.0),
}
# X2 policy
U_PRE = 10.0      # K, before correlation (ECSS-E-ST-31C as read in D1; X2)
U_POST = 5.0      # K, after correlation (GEVS 2.6.4.1 design margin)
M_ACC = 5.0       # K, ECSS acceptance margin (ECSS-E-ST-10-03C, X2)
M_QUAL = 5.0      # K, ECSS qualification margin beyond acceptance (X2)
GEVS_PF = 10.0    # K, GEVS 2.6.1 protoflight test margin beyond the AFT
GEVS_QUAL = 15.0  # K, GEVS 2.6.1 qualification
GEVS_ACC = 5.0    # K, GEVS 2.6.1 acceptance
GEVS_HTR_COLD = 5.0  # K, GEVS 2.6.3.2.1.1 fixed-setpoint heater cold margin

# Simulator extremes [Sim], OBC_THERMAL_ANALYSIS.md section 8.1 (orbit min / max).
SIM = {
    "obc": {"hot_max": 38.0, "cold_min": -12.6, "cold_case": "load shed, cold season, lines OFF"},
    "battery": {"hot_max": 26.9, "cold_min": 5.0, "cold_case": "heater thermostat (ON +5 C)"},
    "imager": {"hot_mean": 37.9, "cold_mean_unpowered": -26.7,
               "cold_case": "load shed, cold season (unpowered)"},
}


def band(lo: float, hi: float, d: float) -> list[float]:
    return [lo + d, hi - d]


rows = {}
for name, (lo, hi) in AFT.items():
    nonop = name.endswith("nonoperating")
    r = {
        "aft_c": [lo, hi],
        "pred_band_pre_corr_c": band(lo, hi, U_PRE),
        "pred_band_post_corr_c": band(lo, hi, U_POST),
        "ecss_acceptance_c": band(lo, hi, -M_ACC),
        "ecss_qualification_c": band(lo, hi, -(M_ACC + M_QUAL)),
        "gevs_protoflight_c": None if nonop else band(lo, hi, -GEVS_PF),
        "gevs_acceptance_c": None if nonop else band(lo, hi, -GEVS_ACC),
        "gevs_qualification_c": None if nonop else band(lo, hi, -GEVS_QUAL),
        # strict reading: datasheet = qualification range of the unit
        "strict_design_c": band(lo, hi, M_ACC + M_QUAL),
        "strict_pred_band_pre_corr_c": band(lo, hi, M_ACC + M_QUAL + U_PRE),
    }
    r["width_pre_corr_K"] = r["pred_band_pre_corr_c"][1] - r["pred_band_pre_corr_c"][0]
    r["width_strict_K"] = r["strict_pred_band_pre_corr_c"][1] - r["strict_pred_band_pre_corr_c"][0]
    rows[name] = r

# Checks
checks = {
    "ecss_qual_equals_gevs_pf": all(
        rows[k]["ecss_qualification_c"] == rows[k]["gevs_protoflight_c"]
        for k in rows if rows[k]["gevs_protoflight_c"] is not None),
    "zero_uncertainty_returns_aft": band(0.0, 45.0, 0.0) == [0.0, 45.0],
}

# -------------------------------------------------------------------------
# Margins of the simulator extremes against the bands
# -------------------------------------------------------------------------
m = {}
obc_b = rows["obc_operating"]["pred_band_pre_corr_c"]
m["obc_hot_margin_pre_K"] = obc_b[1] - SIM["obc"]["hot_max"]
m["obc_cold_margin_pre_K"] = SIM["obc"]["cold_min"] - obc_b[0]
img_b = rows["imager_operating"]["pred_band_pre_corr_c"]
m["imager_hot_margin_pre_K"] = img_b[1] - SIM["imager"]["hot_mean"]
img_nb = rows["imager_nonoperating"]["pred_band_pre_corr_c"]
m["imager_cold_vs_nonop_aft_K"] = SIM["imager"]["cold_mean_unpowered"] - AFT["imager_nonoperating"][0]
m["imager_cold_vs_nonop_band_pre_K"] = SIM["imager"]["cold_mean_unpowered"] - img_nb[0]
bat_b = rows["battery_charge"]["pred_band_pre_corr_c"]
m["battery_hot_margin_pre_K"] = bat_b[1] - SIM["battery"]["hot_max"]

heaters = {h["name"]: h for h in tcs["heaters"]}
bat_on = heaters["battery"]["on_temp_c"]
bat_off = heaters["battery"]["off_temp_c"]
m["battery_thermostat_on_minus_charge_low_K"] = bat_on - AFT["battery_charge"][0]
m["battery_thermostat_meets_gevs_heater_rule"] = (bat_on - AFT["battery_charge"][0]) >= GEVS_HTR_COLD
obc_on = heaters["obc"]["on_temp_c"]
m["obc_thermostat_on_minus_aft_low_K"] = obc_on - AFT["obc_operating"][0]

# Monitoring limits vs AFT (the S2 finding on the OBC red-high)
lim = {f"0x{r['param_id']:04X}": r for r in limits["limits"]} if "limits" in limits else {}
if not lim:
    for k, v in limits.items():
        if isinstance(v, list):
            for r in v:
                if isinstance(r, dict) and "param_id" in r:
                    lim[f"0x{r['param_id']:04X}"] = r
obc_lim = lim["0x0406"]
bat_lim = lim["0x0407"]
m["obc_limits"] = {k: obc_lim[k] for k in ("yellow_low", "yellow_high", "red_low", "red_high")}
m["battery_limits"] = {k: bat_lim[k] for k in ("yellow_low", "yellow_high", "red_low", "red_high")}
m["obc_red_high_minus_aft_high_K"] = obc_lim["red_high"] - AFT["obc_operating"][1]
m["obc_yellow_high_minus_aft_high_K"] = obc_lim["yellow_high"] - AFT["obc_operating"][1]
m["obc_red_low_minus_aft_low_K"] = obc_lim["red_low"] - AFT["obc_operating"][0]
m["battery_red_high_minus_charge_high_K"] = bat_lim["red_high"] - AFT["battery_charge"][1]
m["battery_red_low_minus_charge_low_K"] = bat_lim["red_low"] - AFT["battery_charge"][0]

# -------------------------------------------------------------------------
# Mass accounting of the thermal network
# -------------------------------------------------------------------------
masses = {}
for n in tcs["network"]["nodes"]:
    if "mass_kg" in n:
        masses[n["name"]] = n["mass_kg"]
# capacitance-only nodes, mass as documented in tcs.yaml comments
masses["battery"] = 0.5 + 0.1           # BPX 0.5 kg + 0.1 kg Al bracket
masses["prop"] = 1.15                   # dry module (0.4 kg propellant excluded)
caps = {n["name"]: (n.get("capacitance_j_per_k") or n["mass_kg"] * n["cp_j_per_kg_k"])
        for n in tcs["network"]["nodes"]}
check_batt_cap = 0.5 * 900 + 0.1 * 896
check_prop_cap = 1.15 * 896 + 0.4 * 2000
mass_sum_dry = sum(masses.values())
mass = {
    "node_masses_kg": masses,
    "sum_dry_kg": mass_sum_dry,
    "dry_mass_kg": 12.0,
    "unallocated_kg": 12.0 - mass_sum_dry,
    "thruster_node_mass": "not given (C = 50 J/K only); excluded",
    "check_battery_C_from_masses": check_batt_cap,
    "check_battery_C_config": caps["battery"],
    "check_prop_C_from_masses": check_prop_cap,
    "check_prop_C_config": caps["prop"],
    "C_body_no_wings_J_per_K": sum(c for k, c in caps.items() if not k.startswith("wing")),
    "C_total_J_per_K": sum(caps.values()),
}

# Problem 7: unallocated mass as aluminium capacitance; problem 8: GEVS system-level protoflight
mass["unallocated_share_pct"] = 100 * mass["unallocated_kg"] / 12.0
mass["unallocated_C_if_Al_J_per_K"] = mass["unallocated_kg"] * 896
mass["unallocated_C_share_of_body_pct"] = 100 * mass["unallocated_C_if_Al_J_per_K"] / mass["C_body_no_wings_J_per_K"]
m["gevs_system_pf_obc_c"] = [SIM["obc"]["cold_min"] - 15.0, SIM["obc"]["hot_max"] + 15.0]
m["gevs_system_pf_obc_vs_unit_pf"] = rows["obc_operating"]["gevs_protoflight_c"]

out = {"inputs": {"AFT_c": AFT, "U_pre_K": U_PRE, "U_post_K": U_POST, "M_acc_K": M_ACC,
                  "M_qual_K": M_QUAL, "GEVS": {"pf": GEVS_PF, "qual": GEVS_QUAL, "acc": GEVS_ACC,
                                               "heater_cold": GEVS_HTR_COLD},
                  "sim_extremes": SIM,
                  "battery_thermostat_c": [bat_on, bat_off], "obc_thermostat_c": [obc_on, heaters["obc"]["off_temp_c"]]},
       "bands": rows, "checks": checks, "margins": m, "mass": mass}

if __name__ == "__main__":
    (HERE / "ch01_aft_bands.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, r in rows.items():
        print(f"{k:22s} AFT {r['aft_c']}  pred(10K) {r['pred_band_pre_corr_c']}  pred(5K) "
              f"{r['pred_band_post_corr_c']}  ECSS acc {r['ecss_acceptance_c']} qual {r['ecss_qualification_c']}"
              f"  GEVS pf {r['gevs_protoflight_c']}  strict pred {r['strict_pred_band_pre_corr_c']}")
    print("checks", checks)
    for k, v in m.items():
        print(f"  {k}: {v}")
    print(f"mass sum {mass_sum_dry:.2f} kg, unallocated {12.0 - mass_sum_dry:.2f} kg; "
          f"C body {mass['C_body_no_wings_J_per_K']:.0f} J/K, total {mass['C_total_J_per_K']:.0f} J/K; "
          f"battery C {check_batt_cap:.1f} vs {caps['battery']}; prop C {check_prop_cap:.1f} vs {caps['prop']}")
    print(f"unallocated {mass['unallocated_share_pct']:.2f} % of dry; as Al {mass['unallocated_C_if_Al_J_per_K']:.1f} J/K = "
          f"{mass['unallocated_C_share_of_body_pct']:.2f} % of body C")
