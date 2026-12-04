#!/usr/bin/env python3
"""S8 Chapter 7: numerical answers to the end-of-chapter problems (writes ch07_problems.json)."""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve()
op = json.load(open(HERE.parent / "ch07_pa_operating_point.json"))
th = json.load(open(HERE.parent / "ch07_pa_thermal.json"))
a = {}
# P7.1 back-off QPSK vs OQPSK at ACPR -30 dBc; hard-limit ACPR
a["p1_obo_qpsk"] = op["obo_for_acpr30_QPSK_db"]
a["p1_obo_oqpsk"] = op["obo_for_acpr30_OQPSK_db"]
a["p1_hl_qpsk"] = op["acpr_hardlimit_QPSK_db"]
a["p1_hl_oqpsk"] = op["acpr_hardlimit_OQPSK_db"]
# P7.2 DC for 1 W at 25 % PAE (ignoring input drive)
a["p2_dc_w"] = 1.0 / 0.25
a["p2_diss_w"] = a["p2_dc_w"] - 1.0
# P7.3 harmonic filter: intrinsic 2nd harmonic -20 dBc, requirement -60 dBc -> 40 dB at 4400 MHz, fc 2500
need = 40.0
w = 4400 / 2500
bw = lambda n: 10 * math.log10(1 + w ** (2 * n))
e2 = 10 ** 0.01 - 1
ch = lambda n: 10 * math.log10(1 + e2 * math.cosh(n * math.acosh(w)) ** 2)
a["p3_butter_order"] = next(n for n in range(1, 30) if bw(n) >= need)
a["p3_cheb_order"] = next(n for n in range(1, 30) if ch(n) >= need)
a["p3_cheb_att_db"] = ch(a["p3_cheb_order"])
# P7.4 final-stage dissipation that reaches the 150 C derated limit at the 65 C node red limit
a["p4_max_diss_w"] = (150.0 - 65.0) / 8.0
# P7.5 EIRP of a 0.25 / 1 / 2 W ladder with 3 dBi; margin change against 2 W
for p in (0.25, 1.0, 2.0):
    a[f"p5_eirp_{p}W_dbw"] = 10 * math.log10(p) + 3.0
    a[f"p5_dmargin_{p}W_db"] = 10 * math.log10(p / 2.0)
# P7.6 node temperature after a 600 s pass from receive-only equilibrium, sink 20 C
a["p6_T_after_pass"] = th["sink20"]["T_after_600s"]
a["p6_margin_to_yellow"] = 55.0 - th["sink20"]["T_after_600s"]
# P7.7 supply droop 12 V -> 10.8 V for a voltage-limited saturated PA: Psat ~ V^2
a["p7_psat_change_db"] = 20 * math.log10(10.8 / 12.0)
# P7.8 node after 600 s at the 5.0 W level with a 25 % final stage (DC 23 W, heat 18 W)
C, G, tau = th["C_J_per_K"], th["G"], th["tau_s"]
q = op["tx_dc_at_5W_and_25pct_final"] - 5.0
t_rx = th["sink20"]["T_rx_only"]
a["p8_heat_w"] = q
a["p8_T_after_600s"] = t_rx + (q / G) * (1 - math.exp(-600 / tau))
a["p8_T_steady"] = t_rx + q / G
json.dump(a, open(HERE.with_suffix(".json"), "w"), indent=1)
for k, v in a.items():
    print(f"{k:28s} {v:.4f}" if isinstance(v, float) else f"{k:28s} {v}")

# text support (Section 7.4.4 and 7.6.1)
e = {}
t40 = th["sink40"]["T_rx_only"]
e["t5W_sink40_reach_55_s"] = -tau * math.log(1 - (55.0 - t40) / (q / G))
e["final_diss_5W_w"] = op["final_dc_at_5W_and_25pct"] - 5.0
e["margin_quarter_watt_high_troll_db"] = 23.4 - 10 * math.log10(2.0 / 0.25)   # ch05 corrected HIGH margin
e["n_tau_between_passes"] = 1200 / tau
a.update(e)
json.dump(a, open(HERE.with_suffix(".json"), "w"), indent=1)
for k, v in e.items():
    print(f"{k:34s} {v:.3f}")
