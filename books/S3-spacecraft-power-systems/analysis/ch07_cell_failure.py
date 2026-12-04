#!/usr/bin/env python3
"""S3 ch. 7 -- one failed cell in the 8S-1P pack (WE7.2, Fig. 7.2).

Shorted cell: the pack becomes 7S with the same per-cell OCV law; open cell:
the single string is broken and the pack delivers nothing (1P).  Pack OCV per
cell from the linear config law (3.0-4.2 V per cell, eps.yaml 24.0-33.6 V) and,
as a second route, the datasheet-anchored curve of ch06_ocv_compare.  Compared
with the bus-protection ladder of simulation.yaml and with the simulator's
injection model (fixed -3.7 V, eps_basic).
"""
from __future__ import annotations

import json

import numpy as np
import yaml
from scipy.optimize import brentq

import ch05_orbit_power as op

simc = yaml.safe_load((op.REPO / "sim/configs/eosat1/simulation.yaml").read_text())["eps"]
bp = simc["bus_protection"]
bat = op.eps["battery"]
oc = json.loads((op.HERE / "out" / "ch06_ocv_compare.json").read_text())
a, b, sg = (oc["numbers"][k]["value"] for k in ("ocv_a", "ocv_b", "ocv_sigma"))
cell_anch = lambda s: 4.2 - a * (1 - s) - b * (np.exp(-s / sg) - np.exp(-1 / sg))
v0c, v1c = bat["soc_0_v"] / 8, bat["soc_100_v"] / 8
cell_lin = lambda s: v0c + (v1c - v0c) * s
DOD = op.base["H5.DoD_nameplate"]["value"]
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<44s} {v:>9.4g} {unit:<4s} {note}")


for tag, cell in (("lin", cell_lin), ("anch", cell_anch)):
    rec(f"v7_full_{tag}", 7 * cell(1.0), "V")
    rec(f"v7_at_4p0_{tag}", 7 * 4.0, "V")
    for lvl in ("uv_v", "eps_safe_v", "aocs_safe_v", "cascade_v"):
        v = bp[lvl]
        s7 = brentq(lambda s: 7 * cell(s) - v, 0.0, 1.0) if 7 * cell(0) < v < 7 * cell(1) else (1.0 if v >= 7 * cell(1) else 0.0)
        s8 = brentq(lambda s: 8 * cell(s) - v, 0.0, 1.0)
        rec(f"soc_{lvl}_7S_{tag}", s7, "", f"{v} V")
        rec(f"soc_{lvl}_8S_{tag}", s8, "")
    # nominal orbit with a shorted cell: start of eclipse at 100 % (charged), end after DoD
    rec(f"v7_eclipse_end_from100_{tag}", 7 * cell(1 - DOD), "V")
    rec(f"v7_eclipse_end_from90_{tag}", 7 * cell(0.9 - DOD), "V")
# simulator model: -3.7 V offset on the loaded 8S voltage
for s in (1.0, 0.9, 0.5):
    rec(f"sim_inject_v_at_{int(s*100)}", 8 * cell_lin(s) - 3.7, "V", "8S linear - 3.7 V")
    rec(f"true_7S_lin_v_at_{int(s*100)}", 7 * cell_lin(s), "V")
rec("bus_cap_v", 33.4, "V", "eps_basic BUS_CAP_V")
# proposed cell-count-aware ladder: scale each level by 7/8 when a short is detected
for lvl in ("uv_v", "eps_safe_v", "aocs_safe_v", "cascade_v"):
    rec(f"ladder7_{lvl}", bp[lvl] * 7 / 8, "V", "level x 7/8 (same per-cell voltage, same SoC)")
# detection: pack voltage step on a short, at mid SoC
rec("short_step_mid_soc_lin", cell_lin(0.5), "V")
# open cell: capacity
rec("open_cell_capacity_Wh", 0.0, "Wh", "1P: string broken")
s = np.linspace(0, 1, 401)
json.dump({"numbers": out, "curves": {"soc": s.tolist(), "v8_lin": (8 * cell_lin(s)).tolist(),
                                       "v7_lin": (7 * cell_lin(s)).tolist(),
                                       "v8_anch": (8 * cell_anch(s)).tolist(),
                                       "v7_anch": (7 * cell_anch(s)).tolist(),
                                       "ladder": bp}},
          open(op.HERE / "out" / "ch07_cell_failure.json", "w"), indent=1)
