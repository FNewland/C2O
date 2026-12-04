#!/usr/bin/env python3
"""D4 Chapter 9 -- EEE parts: part-level selection, declared components list (DCL) check against
the EOSAT-1 parts policy, and the activation energy implied by the EEE-INST-002 PEM burn-in table.

Inputs
  sim/configs/eosat1/subsystems/eps.yaml        design_life_years (3.0), power_lines
  sim/configs/eosat1/subsystems/tcs.yaml        OBC unit alarm band (PDM unit band, A9-1)
  analysis/data/ch09_pdm_dcl.yaml               the PDM-A declared components list
Published values
  EEE-INST-002 sec. 6 (typical mission duration: Level 1 >= 5 y; Level 2 1-5 y; Level 3 <1 to 2 y)
  DUGAN-NEPP slide 2 (risk class A > 5 y; B 2-5 y; C < 2 y; D < 1 y)
  EEE-INST-002 Section M4 Table 2, step 7 (static burn-in minimum hours, Levels 2 and 3):
      160 h at 125 C, 300 h at 105 C, 590 h at 85 C, 1040 h at 70 C; Level 1: 240/445/885/1560 h.
Run:  python3 analysis/ch09_parts.py [--json]
"""
from __future__ import annotations
import itertools, json, math, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
tcs = yaml.safe_load((CFG / "subsystems" / "tcs.yaml").read_text(encoding="utf-8"))
dcl = yaml.safe_load((HERE / "data" / "ch09_pdm_dcl.yaml").read_text(encoding="utf-8"))

KB = 8.617333262e-5  # eV/K
R = {}

# ---- 1. part level and risk class from mission duration ----------------------------------
life = float(eps["array_losses"]["design_life_years"])
def eee_level(y):          # EEE-INST-002 typical mission durations
    return [lvl for lvl, lo, hi in ((1, 5.0, 1e9), (2, 1.0, 5.0), (3, 0.0, 2.0)) if lo <= y <= hi]
def risk_class(y):         # DUGAN-NEPP
    return [c for c, lo, hi in (("A", 5.0, 1e9), ("B", 2.0, 5.0), ("C", 0.0, 2.0), ("D", 0.0, 1.0)) if lo <= y <= hi]
R["design_life_y"] = life
R["eee_levels_matching"] = eee_level(life)
R["risk_classes_matching"] = risk_class(life)
R["iod_9_month_levels"] = eee_level(0.75)
R["iod_9_month_classes"] = risk_class(0.75)

# ---- 2. DCL check ------------------------------------------------------------------------
band = tcs["event_thresholds"]["temperature_alarm"]["obc"]
assert band == dcl["unit_temp_c"], "PDM unit band must equal the OBC alarm band (A9-1)"
pol = dcl["policy_level"]
rows, n_parts, n_lines = [], 0, 0
counts = {"compliant": 0, "nonconforming_level": 0, "open": 0}
qty_by_level = {}
for p in dcl["parts"]:
    issues = []
    n_lines += 1; n_parts += p["qty"]
    lvl = p["level"]
    qty_by_level[str(lvl)] = qty_by_level.get(str(lvl), 0) + p["qty"]
    if lvl is None:
        issues.append("part not selected (TBD)")
    elif lvl > pol:
        how = ("upscreen per EEE-INST-002 M4 (PEM-INST-001) + waiver, or replace" if p["package"] == "plastic"
               else "procure to a MIL/ESCC specification, or screen + waiver")
        issues.append(f"Level {lvl} against policy Level {pol}: {how}")
    if p["temp_c"] is None:
        issues.append("temperature range unknown")
    else:
        lo, hi = p["temp_c"]
        if lo > band[0] or hi < band[1]:
            issues.append("rated range does not cover unit band")
    if p["lead_finish"] == "unverified":
        issues.append("lead finish unverified (pure-tin check open)")
    active = p["family"].startswith(("microcircuit", "transistor"))
    if active and p["radiation_data"] == "none":
        issues.append("no radiation data: RHA route open (Chapter 11)")
    hard = [i for i in issues if not i.startswith("lead finish")]
    status = "open" if any(("TBD" in i) or ("unknown" in i) for i in issues) else (
        "nonconforming_level" if any(i.startswith("Level") for i in issues) else "compliant")
    if status == "compliant" and any(i.startswith("no radiation") for i in issues):
        status = "open"
    counts[status] += 1
    rows.append({"ref": p["ref"], "part": p["part"], "level": lvl, "qty": p["qty"], "status": status, "issues": issues})
R["dcl_lines"] = n_lines
R["dcl_parts"] = n_parts
R["dcl_status_counts"] = counts
R["dcl_qty_by_level"] = qty_by_level
R["dcl_rows"] = rows
# share of the board's part count that is below policy
below = sum(r["qty"] for r in rows if r["status"] == "nonconforming_level")
R["parts_below_policy"] = below
R["fraction_parts_below_policy"] = round(below / n_parts, 3)
pem_flight = sum(p["qty"] for p in dcl["parts"] if p["level"] == 3 and p["package"] == "plastic")
R["pem_flight_parts_per_board"] = pem_flight

# ---- 3. EEE-INST-002 PEM burn-in table: implied activation energy -------------------------
bi = {125.0: 160.0, 105.0: 300.0, 85.0: 590.0, 70.0: 1040.0}   # Level 2/3 minimum hours
bi1 = {125.0: 240.0, 105.0: 445.0, 85.0: 885.0, 70.0: 1560.0}  # Level 1
def ea(t1, h1, t2, h2):
    T1, T2 = t1 + 273.15, t2 + 273.15
    return KB * math.log(h2 / h1) / (1.0 / T2 - 1.0 / T1)
pairs = {f"{a:.0f}-{b:.0f}": round(ea(a, bi[a], b, bi[b]), 3) for a, b in itertools.combinations(sorted(bi, reverse=True), 2)}
R["burnin_ea_pairs_eV"] = pairs
# least-squares fit of ln(h) vs 1/T  (second method)
import numpy as np
x = np.array([1.0 / (t + 273.15) for t in bi]); y = np.log(np.array(list(bi.values())))
slope, icpt = np.polyfit(x, y, 1)
R["burnin_ea_fit_eV"] = round(float(slope * KB), 3)
x1 = np.array([1.0 / (t + 273.15) for t in bi1]); y1 = np.log(np.array(list(bi1.values())))
R["burnin_ea_fit_level1_eV"] = round(float(np.polyfit(x1, y1, 1)[0] * KB), 3)
R["level1_to_level2_hours_ratio"] = sorted({round(bi1[t] / bi[t], 3) for t in bi})
# acceleration factor 125 C vs 60 C (unit hot alarm) with the implied Ea
Ea = R["burnin_ea_fit_eV"]
AF = math.exp(Ea / KB * (1 / (60 + 273.15) - 1 / (125 + 273.15)))
R["AF_125C_vs_60C"] = round(AF, 2)
R["equiv_hours_at_60C_of_160h_at_125C"] = round(160 * AF, 0)
# second check: AF from the table's own 70 C row extrapolated
R["check_AF_125_vs_70_from_table"] = round(bi[70.0] / bi[125.0], 3)
R["check_AF_125_vs_70_from_fit"] = round(math.exp(Ea / KB * (1 / 343.15 - 1 / 398.15)), 3)
# calendar time for the Level 2 PEM screen of one board's PEMs (static + dynamic burn-in at 125 C)
R["pem_burnin_hours_static_plus_dynamic_125C"] = 2 * bi[125.0]
R["pem_burnin_days_static_plus_dynamic_125C"] = round(2 * bi[125.0] / 24.0, 1)
# PDA limit: max defective parts allowed in a lot of N for Level 2 (10 %)
for N in (20, 45):
    R[f"pda_max_rejects_lot_{N}_level2"] = math.floor(0.10 * N)

# ---- 4. lot common cause on the PDM pair (Problem 9.4) -----------------------------------
# PDM path rate 750 FIT (EXTENSION X2), 3.0 y; pair treated as hot parallel for this comparison;
# a fraction beta of each path's rate is a shared lot defect that fails both paths together.
T_h = life * 365.25 * 24
lam = 750e-9
Rs = math.exp(-lam * T_h)
R_ind = 1 - (1 - Rs) ** 2
def pair_beta(beta):
    lc, li = beta * lam, (1 - beta) * lam
    return math.exp(-lc * T_h) * (1 - (1 - math.exp(-li * T_h)) ** 2)
R["pdm_path_R_3y"] = round(Rs, 5)
R["pdm_pair_R_indep"] = round(R_ind, 6)
for b in (0.05, 0.10):
    R[f"pdm_pair_R_beta_{b}"] = round(pair_beta(b), 6)
    R[f"pdm_pair_unrel_ratio_beta_{b}"] = round((1 - pair_beta(b)) / (1 - R_ind), 2)
# Problem 9.2: microcontroller rated to 85 C max operating -> 590 h static + 590 h dynamic
R["mcu_burnin_hours_85C"] = 2 * bi[85.0]
R["mcu_burnin_days_85C"] = round(2 * bi[85.0] / 24, 1)
R["pda_max_rejects_lot_30_level2"] = math.floor(0.10 * 30)


# ---- 5. ECSS-Q-ST-60C Rev.4 matte-tin condition: power function = V > 15 V AND I > 2 A ----
sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))["eps"]
P_all = (eps["obc_power_w"] + eps["transponder_rx_power_w"] + eps["transponder_hi_power_w"] + eps["payload_power_w"]
         + eps["fpa_cooler_power_w"] + sum(sim["line_power_w"][k] for k in ("htr_bat", "htr_obc", "aocs_wheels", "prop")))
R["pdm_input_all_lines_W"] = round(P_all, 1)
for v in (eps["battery"]["soc_0_v"], eps["battery"]["voltage_nom"]):
    R[f"pdm_input_current_all_on_{v:.1f}V_A"] = round(P_all / v, 2)
R["pdm_input_is_power_function"] = (eps["battery"]["voltage_nom"] > 15.0) and (P_all / eps["battery"]["voltage_nom"] > 2.0)
R["largest_single_line_current_A"] = round(max(eps["fpa_cooler_power_w"], sim["line_power_w"]["prop"]) / eps["battery"]["soc_0_v"], 3)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=1))
    else:
        for k, v in R.items():
            if k == "dcl_rows":
                for r in v:
                    print(f"  {r['ref']:8s} {r['part']:32s} L{r['level']} x{r['qty']:<3d} {r['status']:20s} {'; '.join(r['issues'])}")
            else:
                print(f"{k}: {v}")

