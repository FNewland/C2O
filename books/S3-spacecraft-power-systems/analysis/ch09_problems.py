#!/usr/bin/env python3
"""S3 chapter 9 -- numerical answers to the end-of-chapter problems.

Each answer reuses the chapter's inputs; assumptions are stated per problem
and repeated in the problem text.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ans = {}


def rec(k, v, note=""):
    ans[k] = v
    print(f"{k:10s} {v:12.4g}  {note}")


# P9.1 inductor ripple at OP1 (39.27 -> 30.0 V), ideal duty: the WE9.1 inductor at 150 kHz, and 150 uH at 300 kHz
buck_all = json.loads((OUT / "ch09_buck.json").read_text())
buck = buck_all["operating_points"]["OP1_BOL_hot_peak"]
vin, vout = 39.27, 30.0
d = vout / vin
L1 = buck_all["L_H"]
rec("P9.1a", (vin - vout) * d / (L1 * 150e3), "A p-p, WE9.1 inductor, 150 kHz")
rec("P9.1b", (vin - vout) * d / (150e-6 * 300e3), "A p-p, 150 uH, 300 kHz")
rec("P9.1c", buck["p_sw"] * 2, "W switching loss at OP1 if f doubles")
rec("P9.1L", L1 * 1e6, "uH WE9.1 inductor")
# P9.2 frequency at which switching loss equals conduction loss (OP1, both FETs, Rds 75 mOhm hot, 20 ns)
i_out, rds, ttr = buck["iout"], 0.075, 20e-9
p_cond = i_out ** 2 * rds          # d + (1-d) = 1, ripple ignored
f_eq = p_cond / (vin * i_out * ttr)
rec("P9.2", f_eq / 1e3, "kHz where 0.5 V I t f x 2 = I^2 Rds")
rec("P9.2b", buck["p_sw"] / buck["p_cond"], "ratio switching/conduction at 150 kHz (OP1, Table 9.2)")
mp = json.loads((OUT / "ch09_mppt.json").read_text())["runs"]
l01 = next(r["loss_Wh"] for r in mp if r["tracker"] == "po" and abs(r["step_v"] - 0.1) < 1e-9)
l10 = next(r["loss_Wh"] for r in mp if r["tracker"] == "po" and abs(r["step_v"] - 1.0) < 1e-9)
# P9.3 yearly energy difference, 1.0 V vs 0.1 V steps, the four wing-string channels
rec("P9.3", (l10 - l01) * 4 * 15.24 * 365.25, "Wh per year (four wing-string channels)")
rec("P9.3b", (l10 - l01) * 4 * 15.24 * 365.25 / (22.9 * 24), "days of nominal load energy")
# P9.4 cold charge: C/5 limit below 10 C [ASSUMPTION], 3.5 Ah -> 0.70 A; restore 13.3 Wh at 31.5 V, eta 0.94
i_c = 3.5 / 5
rec("P9.4a", i_c, "A")
rec("P9.4b", 13.34 / (i_c * 31.5 * 0.94) * 60, "min to restore the eclipse energy")
rec("P9.4c", (1 - 0.35756) * 94.488 - 13.34 / (i_c * 31.5 * 0.94) * 60, "min of sunlight left")
# P9.5 EOCV 4.0 V/cell
rec("P9.5a", (32.0 - 24.0) / 9.6 * 100, "% SoC ceiling on the linear OCV")
cccv = json.loads((OUT / "ch09_cccv.json").read_text())["summary"]["B_cccv_32.0"]
ocv_exit = 24.0 + 9.6 * cccv["soc_eclipse_exit"] / 100
rec("P9.5b", ocv_exit, "V OCV at eclipse exit")
rec("P9.5c", ocv_exit - 28.4, "V above the UV flag")
# P9.6 input filter for 40 dB at 150 kHz (second order, 40 dB/decade above resonance), C = 22 uF
fr = 150e3 / 10 ** (40 / 40)
L = 1 / ((2 * math.pi * fr) ** 2 * 22e-6)
rec("P9.6a", fr / 1e3, "kHz resonance")
rec("P9.6b", L * 1e6, "uH")
rec("P9.6c", math.sqrt(L / 22e-6), "ohm characteristic impedance (vs 38.4 ohm)")
rec("P9.6d", 20 * math.log10(38.4 / math.sqrt(L / 22e-6)), "dB below 38.4 ohm (undamped Z0)")
# P9.7 POL heat: 0.88 efficient converters on the fixed nominal loads (18.9 W)
rec("P9.7a", 5.5 * (1 - 0.88), "W heat in the payload's converter while imaging")
rec("P9.7b", 18.9 * (1 - 0.88), "W heat in POL converters, fixed nominal loads")
# P9.8 temperature at which the string Voc reaches 0.75 x 75 V (dVoc/dT -6.0 mV/K, EXT-S3-09)
v_lim = 0.75 * 75.0 / 18
rec("P9.8", 28.0 + (v_lim - 2.700) / (-6.0e-3), "C")
(OUT / "ch09_problems.json").write_text(json.dumps(ans, indent=1))
# auxiliary numbers quoted in the chapter text (WE9.2)
po = [r for r in mp if r["tracker"] == "po"]
rec("aux_ideal_avg_W", po[1]["E_ideal_Wh"] / ((1 - 0.35756) * 94.488 / 60), "W wing-string channel average over the arc")
rec("aux_loss_ratio_1p0_0p1", l10 / l01, "loss ratio 1.0 V / 0.1 V step")
sh = json.loads((OUT / "ch09_mppt.json").read_text())["shaded"]
rec("aux_shaded_fraction", sh["po_settle_p"] / sh["maxima"][0][1], "P&O / global")
rec("aux_safe_surplus_W", 80.16 - 12.14, "W sunlit surplus, Sun-pointing survival (ch11_safe_mode)")
(OUT / "ch09_problems.json").write_text(json.dumps(ans, indent=1))
st = json.loads((OUT / "ch09_stability.json").read_text())["summary"]
bk = json.loads((OUT / "ch09_buck.json").read_text())
rec("aux_ripple_mV_one_channel", bk["ripple_max_A"] * st["Zbus_150kHz_ohm"] * 1e3, "mV pp at the bus from one channel's OP3 ripple")
rec("aux_cold_vmp_over_voc", 53.22 / 58.10, "cold Vmp/Voc")
(OUT / "ch09_problems.json").write_text(json.dumps(ans, indent=1))
