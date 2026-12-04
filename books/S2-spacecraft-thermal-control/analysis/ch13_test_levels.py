"""S2 Chapter 13 -- WE13.1 test temperatures per unit, and the system-level plateau limits.

Inputs
  * Allowable/qualified ranges: EOSAT1_EXTENSIONS.md X1 (BPX, iOBC, TriScape100 datasheets).
  * Flight predictions: the simulator's 16-node network, periodic steady state per case
    (docs/plan_2026-11/obc_thermal/network_summary.json, quoted in OBC_THERMAL_ANALYSIS.md 8.1) [Sim].
  * Margin policy: X2 / GEVS 2.6.1 (protoflight 10 C, acceptance 5 C beyond AFT; 5 C uncertainty margin
    2.6.4.1); ECSS chain as taught in Ch. 1 and Ch. 11 (10 K pre-correlation uncertainty, +5 K
    acceptance, +5 K qualification).

Method
  1. Operating prediction band per unit = min/max over the operational cases with heater lines ON
     (nominal cooler off, nominal with cooler, long safe, load shed with heaters, cold-season load shed
     with heaters, hot). Non-operating band for the imager = load-shed cases with the payload off.
  2. ECSS chain: design = prediction -/+ 10 K; acceptance = design -/+ 5 K; qualification = acceptance
     -/+ 5 K. A unit is covered when its qualified (datasheet) range contains the qualification range.
     Thermostat-controlled cold ends use the ON setpoint less the 0.5 K sensor accuracy (X5) instead of
     the prediction minus uncertainty, as a heater-held node has no free cold prediction.
  3. GEVS reading A (X1 as written: AFT = datasheet range): protoflight test = AFT -/+ 10 C.
     GEVS reading B (AFT set by the thermal engineer = prediction -/+ 5 C uncertainty margin):
     protoflight test = prediction -/+ 15 C; check it against the datasheet range.
  4. System-level plateau limits: in a system TVAC every unit moves with the structure. With each
     unit's offset from the structure taken from the hot case (hot plateau) and from the cold-season
     shed case (cold plateau), the structure may go no hotter than min_i(qual_max_i - offset_i) and no
     colder than max_i(qual_min_i - offset_i).

Output: ch13_test_levels.json. Run: python3 ch13_test_levels.py
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SIMRUN = json.loads((REPO / "docs/plan_2026-11/obc_thermal/network_summary.json").read_text())

OPER = ["nominal_nocooler", "nominal", "safe", "shed_htr", "cold_htr", "hot"]
NONOP = ["shed", "cold"]
# The imager is powered only in the nominal and hot cases; in safe mode and load shed it is OFF.
IMAGER_OP = ["nominal_nocooler", "nominal", "hot"]
IMAGER_NONOP = ["safe", "shed", "shed_htr", "cold", "cold_htr"]

# Datasheet (qualified) ranges, X1.  node: (op_min, op_max, nonop_min, nonop_max, heater ON setpoint or None)
UNITS = {
    "battery (BPX, charge)": ("battery", 0.0, 45.0, -20.0, 60.0, 5.0),
    "OBC (iOBC class)": ("obc", -25.0, 65.0, -25.0, 65.0, None),
    "imager (TriScape100)": ("payload", -10.0, 50.0, -25.0, 65.0, None),
}
UNC, ACC, QUAL = 10.0, 5.0, 5.0          # ECSS chain (X2)
GEVS_PF, GEVS_UNC = 10.0, 5.0            # GEVS 2.6.1, 2.6.4.1
SENSOR = 0.5                             # X5


def band(node, cases):
    lo = min(SIMRUN[c][node]["min"] for c in cases)
    hi = max(SIMRUN[c][node]["max"] for c in cases)
    clo = min(cases, key=lambda c: SIMRUN[c][node]["min"])
    chi = max(cases, key=lambda c: SIMRUN[c][node]["max"])
    return lo, hi, clo, chi


out = {"units": {}}
for label, (node, omin, omax, nmin, nmax, ton) in UNITS.items():
    lo, hi, clo, chi = band(node, IMAGER_OP if node == "payload" else OPER)
    d_lo = (ton - SENSOR) if ton is not None else lo - UNC
    d_hi = hi + UNC
    a_lo, a_hi = d_lo - ACC, d_hi + ACC
    q_lo, q_hi = a_lo - QUAL, a_hi + QUAL
    rec = {"node": node, "pred_op": [lo, hi], "pred_op_cases": [clo, chi],
           "datasheet_op": [omin, omax], "datasheet_nonop": [nmin, nmax],
           "ecss_design": [d_lo, d_hi], "ecss_accept": [a_lo, a_hi], "ecss_qual": [q_lo, q_hi],
           "ecss_qual_margin_to_datasheet": [q_lo - omin, omax - q_hi],
           "gevs_A_test": [omin - GEVS_PF, omax + GEVS_PF],
           "gevs_A_beyond_datasheet_K": GEVS_PF,
           "gevs_B_aft": [lo - GEVS_UNC, hi + GEVS_UNC],
           "gevs_B_test": [lo - GEVS_UNC - GEVS_PF, hi + GEVS_UNC + GEVS_PF],
           "gevs_B_margin_to_datasheet": [(lo - GEVS_UNC - GEVS_PF) - omin, omax - (hi + GEVS_UNC + GEVS_PF)]}
    if ton is not None:
        rec["gevs_B_aft"][0] = ton - SENSOR - 5.0 + 5.0   # heater-held: AFT low at setpoint - sensor
        rec["gevs_B_aft"][0] = ton - SENSOR
        rec["gevs_B_test"][0] = ton - SENSOR - 5.0         # GEVS 2.6.3.2.1.1: 5 C for fixed-setpoint heaters
        rec["gevs_B_margin_to_datasheet"][0] = rec["gevs_B_test"][0] - omin
    if node == "payload":
        nlo, nhi, nclo, _ = band(node, IMAGER_NONOP)
        rec["pred_nonop"] = [nlo, nhi]
        rec["pred_nonop_case"] = nclo
        rec["nonop_margin_to_survival"] = nlo - nmin
    out["units"][label] = rec

# System plateau limits from unit offsets to the structure
s_hot = SIMRUN["hot"]["structure"]["max"]
s_cold = SIMRUN["cold"]["structure"]["min"]
hot_lim, cold_lim = {}, {}
for label, (node, omin, omax, nmin, nmax, ton) in UNITS.items():
    off_h = SIMRUN["hot"][node]["max"] - s_hot
    hot_lim[label] = {"offset_K": off_h, "structure_max_C": omax - off_h}
    off_c = SIMRUN["cold"][node]["min"] - s_cold
    lim_min = nmin if node in ("payload", "battery") else omin   # non-operating at the cold plateau
    cold_lim[label] = {"offset_K": off_c, "structure_min_C": lim_min - off_c, "limit_used_C": lim_min}
out["system"] = {
    "structure_hot_pred_C": s_hot, "structure_cold_pred_C": s_cold,
    "hot_limits": hot_lim, "cold_limits": cold_lim,
    "structure_hot_plateau_max_C": min(v["structure_max_C"] for v in hot_lim.values()),
    "hot_limiting_unit": min(hot_lim, key=lambda k: hot_lim[k]["structure_max_C"]),
    "structure_cold_plateau_min_C": max(v["structure_min_C"] for v in cold_lim.values()),
    "cold_limiting_unit": max(cold_lim, key=lambda k: cold_lim[k]["structure_min_C"]),
}
s = out["system"]
s["hot_plateau_above_prediction_K"] = s["structure_hot_plateau_max_C"] - s_hot
s["cold_plateau_vs_prediction_K"] = s["structure_cold_plateau_min_C"] - s_cold
s["ecss_qual_wanted_hot_C"] = s_hot + UNC + ACC + QUAL
s["ecss_qual_wanted_cold_C"] = s_cold - UNC - ACC - QUAL

(HERE / "ch13_test_levels.json").write_text(json.dumps(out, indent=2))
for k, v in out["units"].items():
    print(k)
    for kk, vv in v.items():
        print("   ", kk, [round(x, 2) for x in vv] if isinstance(vv, list) and vv and isinstance(vv[0], float) else vv)
print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items() if not isinstance(v, dict)}, indent=1))
for k in ("hot_limits", "cold_limits"):
    for u, d in s[k].items():
        print(k, u, {a: round(b, 2) for a, b in d.items()})
