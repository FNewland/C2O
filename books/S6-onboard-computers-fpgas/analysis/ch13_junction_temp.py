#!/usr/bin/env python3
"""S6 Ch 13 WE13.2 -- junction temperature of the GR712RC on the EOSAT-1 OBC board.

Thermal path (resistor network, Figure 13.1):
  structure --(G = 0.6 W/K, tcs.yaml obc-structure link, 3 W board)--> board node
  board --(theta_cb, case-to-board)--> case --(theta_jc = 4 K/W, GR712RC data sheet)--> junction
  T_j = T_board + P (theta_jc + theta_cb)

Inputs
  theta_jc = 4 K/W, Tj_max = 150 C, Tcase rating -55..+125 C, core power 10 mW/MHz typ /
  15 mW/MHz max (one core active), static 30/50 mW  [GR712RC-DS rev 2.5, Tables 7, 9, 10]
  1.5 W at 80 MHz (product page) [GR712RC]
  board node: tcs.yaml mass 0.35 kg, G_obc-structure 0.6 W/K, 3 W -> 5 K over structure (H6a)
  board temperatures: V1 predicted OBC hot +33 C, protoflight TVAC hot +43 C (tools/testlevels
  GEVS +10 K), mcs/limits.yaml yellow-high +60 / red-high +70 C, fdir.yaml trip +65 C
  derating: ECSS-Q-ST-30-11C Rev.2 logic IC and EEE-INST-002 microcircuit: Tj <= min(110 C,
  Tj_max - 40 C) (EEE also 0.8 Tj_max) -> 110 C  (D4 Ch 10 section 10.2)
  theta_cb  [ASSUMPTION: 8 K/W for the CQFP-240 soldered by its leads with a thermally
  conductive underfill pad to a copper plane with vias; 20 K/W leads only; 3 K/W with a
  dedicated thermal strap]  -- the three are a sensitivity, not data.
  I/O power [ASSUMPTION: 0.25 W, 3.3 V I/O driving SDRAM and CAN at 80 MHz]
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools" / "testlevels" / "src"))
from c2o_testlevels import gevs_ranges, TempRange  # noqa: E402

R = {}
f = 80.0
core_typ = 10e-3 * f + 0.030
core_max = 15e-3 * f + 0.050
io = 0.25
R["P_core_typ_W"] = core_typ; R["P_core_max_W"] = core_max
R["P_total_typ_W"] = core_typ + io; R["P_total_max_W"] = core_max + io
P = 1.5                                   # product-page figure, design value
R["P_design_W"] = P
theta_jc = 4.0
tjmax = 150.0
tj_lim = min(110.0, tjmax - 40.0, 0.8 * tjmax)
R["Tj_derated_limit_C"] = tj_lim

# board over structure from the configured link (independent route: tcs.yaml comment "~5 K")
G = 0.6; P_board = 3.0
R["board_over_structure_K"] = P_board / G
tau = 0.35 * 900 / G
R["board_tau_s"] = tau

pf = gevs_ranges(TempRange.from_c(-12.6, 33.0))["protoflight"].c
R["protoflight_range_C"] = pf
cases = {"predicted_hot": 33.0, "protoflight_hot": pf[1], "yellow_high": 60.0,
         "fdir_trip": 65.0, "red_high": 70.0}
R["cases_board_C"] = cases
tcb = {"strap_3": 3.0, "pad_vias_8": 8.0, "leads_only_20": 20.0}
tab = {}
for cn, tb in cases.items():
    row = {}
    for kn, cb in tcb.items():
        tj = tb + P * (theta_jc + cb)
        tc = tb + P * cb
        row[kn] = {"Tj_C": round(tj, 1), "Tcase_C": round(tc, 1), "margin_K": round(tj_lim - tj, 1)}
    tab[cn] = row
R["table"] = tab
# limiting case theta_cb = 0: Tj = Tb + P theta_jc
R["limit_theta_cb0_red_high_Tj_C"] = 70.0 + P * theta_jc
# largest allowed board-to-junction resistance at each board temperature
R["theta_jb_max_KperW"] = {cn: round((tj_lim - tb) / P, 1) for cn, tb in cases.items()}
# board temperature at which the leads-only design reaches the derated limit
R["Tboard_at_limit_leads_only_C"] = tj_lim - P * (theta_jc + 20.0)
R["Tboard_at_limit_pad_C"] = tj_lim - P * (theta_jc + 8.0)
# second route: steady state of the RC node by explicit integration (structure fixed at 28 C)
Ts = 28.0; C = 0.35 * 900; Tb = Ts; dt = 1.0
for _ in range(int(10 * tau)):
    Tb += dt * (P_board - G * (Tb - Ts)) / C
R["euler_board_over_structure_K"] = Tb - Ts
# GR712RC case rating vs worst case (red-high, leads only)
R["case_rating_margin_K"] = 125.0 - (70.0 + P * 20.0)
(HERE / "results_ch13_junction.json").write_text(json.dumps(R, indent=1))
print(json.dumps(R, indent=1))
