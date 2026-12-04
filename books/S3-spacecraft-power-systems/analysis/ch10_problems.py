#!/usr/bin/env python3
"""S3 chapter 10 -- numerical answers to the end-of-chapter problems."""
from __future__ import annotations

import json
import math
from pathlib import Path

from ch10_harness import awg_ohm_per_m

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ans = {}


def rec(k, v, note=""):
    ans[k] = v
    print(f"{k:10s} {v:12.4g}  {note}")


# P10.1 battery heater line, 8 W at 24 V: normal current; fuse rating with 0.75 derating; LCL proposed
i_h = 8.0 / 24.0
rec("P10.1a", i_h, "A normal")
rec("P10.1b", i_h / 0.75, "A minimum fuse rating at 0.75 derating")
# P10.2 inrush of 100 uF to 33.4 V through an LCL limiting at 1.0 A; and with no limit, 50 mOhm path
rec("P10.2a", 100e-6 * 33.4 / 1.0 * 1e3, "ms at the 1.0 A limit")
rec("P10.2b", 33.4 / 0.050, "A peak with only 50 mOhm in the path")
# P10.3 maximum one-way length of AWG 28 for 0.625 A within 0.24 V round trip at 60 C
rec("P10.3", 0.24 / (2 * 0.625 * awg_ohm_per_m(28, 60.0)), "m")
# P10.4 main-bus limiter window: above the sum of worst-case line currents at 24 V, below the 6 A pin
tr = json.loads((OUT / "ch10_trips.json").read_text())
rec("P10.4a", tr["sum_imax_24V_A"], "A sum of worst-case currents")
rec("P10.4b", tr["sum_imax_24V_A"] * 1.25, "A with 25 % headroom")
# P10.5 battery loop moment, untwisted (20 mm x 150 mm)
m_un = (22.9 / 28.8) * 0.020 * 0.150
rec("P10.5a", m_un, "A m2 untwisted")
# P10.6 chassis potential from a 0.80 A return current through a 10 mOhm bond
rec("P10.6", 0.80 * 0.010 * 1e3, "mV")
# P10.7 attenuation of the LC stage at f_sw (from ch10_emc)
emc = json.loads((OUT / "ch10_emc.json").read_text())["summary"]
rec("P10.7", emc["filter_attenuation_dB_at_fsw"], "dB")
# P10.8 PDM-A to PDM-B switchover: 1 ms hold-up from 220 uF at the nominal load
i_nom = 22.9 / 28.8
rec("P10.8a", i_nom * 1e-3 / 220e-6, "V droop in 1 ms")
rec("P10.8b", 220e-6 * 1.0 / i_nom * 1e3, "ms to droop 1.0 V")
(OUT / "ch10_problems.json").write_text(json.dumps(ans, indent=1))
