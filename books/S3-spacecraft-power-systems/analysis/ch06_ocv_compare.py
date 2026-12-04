#!/usr/bin/env python3
"""S3 ch. 6 -- the simulator's linear OCV against curved OCV models (WE6.2, Fig. 6.2).

Datasheet-anchored OCV for the EOSAT-1 cell (GomSpace 3500 mAh, GS-cell):

  OCV(s) = 4.2 - a (1 - s) - b [exp(-s/sigma) - exp(-1/sigma)]      [ASSUMPTION: functional form]

with a, b, sigma solved from three datasheet facts at the 1.5 A datasheet
discharge with a cell DC resistance R (EXT-S3-05, 40 mOhm):
  (1) mean OCV over 0-100 % = 3.6 V (nominal voltage),
  (2) loaded voltage 2.5 V at s = 0 (3500 mAh to 2.5 V),
  (3) loaded voltage 2.95 V at s = 400/3500 (3100 mAh to 2.95 V).
Second curve: the measured B0005 pseudo-OCV from ch06_cell_fit (an 18650 of a
different chemistry), to show the spread.  Linear simulator model: pack OCV
24.0 + 9.6 s (eps.yaml).  Outputs the SoC each protection voltage
(simulation.yaml bus_protection, load_shed levels) corresponds to on each model.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import brentq, fsolve

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sim = yaml.safe_load((REPO / "sim/configs/eosat1/simulation.yaml").read_text())["eps"]
epsc = yaml.safe_load((REPO / "sim/configs/eosat1/subsystems/eps.yaml").read_text())["battery"]
fit6 = json.loads((HERE / "out" / "ch06_cell_fit.json").read_text())
R, I_DS, NS = 0.040, 1.5, 8
s_c = 400 / 3500
out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<40s} {v:>10.5g} {unit:<4s} {note}")


def ocv_f(s, a, b, sg):
    return 4.2 - a * (1 - s) - b * (np.exp(-s / sg) - np.exp(-1 / sg))


def eqs(x):
    a, b, sg = x
    ss = np.linspace(0, 1, 4001)
    return [np.trapezoid(ocv_f(ss, a, b, sg), ss) - 3.6,
            ocv_f(0.0, a, b, sg) - I_DS * R - 2.5,
            ocv_f(s_c, a, b, sg) - I_DS * R - 2.95]


sol = fsolve(eqs, [0.5, 1.0, 0.05], xtol=1e-12)
a, b, sg = sol
rec("ocv_a", a, "V"); rec("ocv_b", b, "V"); rec("ocv_sigma", sg, "")
rec("ocv_resid_max", max(abs(r) for r in eqs(sol)), "V")
cell = lambda s: ocv_f(np.asarray(s), a, b, sg)
ss = np.linspace(0, 1, 2001)
mono = bool(np.all(np.diff(cell(ss)) > 0))
rec("ocv_monotonic", mono, "", "must be True")
lin = lambda s: epsc["soc_0_v"] + (epsc["soc_100_v"] - epsc["soc_0_v"]) * np.asarray(s)
b5s = np.array(fit6["curves"]["b0005_soc"]); b5v = np.array(fit6["curves"]["b0005_ocv"])
b5v = b5v + (4.2 - b5v[-1])
b5 = lambda s: np.interp(s, b5s, b5v)

# SoC error of the linear model: SoC the linear model infers from a true OCV
err = []
for s in ss:
    v_pack = NS * cell(s)
    s_lin = (v_pack - epsc["soc_0_v"]) / (epsc["soc_100_v"] - epsc["soc_0_v"])
    err.append(s_lin - s)
err = np.array(err)
rec("lin_soc_err_max", err.max(), "", "linear minus datasheet-anchored")
rec("lin_soc_err_min", err.min(), "")
rec("lin_soc_err_at_s", ss[int(np.argmax(abs(err)))], "")
m20 = ss >= 0.2
rec("lin_soc_err_max_20_100", err[m20].max(), "", "over 20-100 % SoC")
rec("lin_soc_err_at_max_20_100", ss[m20][int(np.argmax(err[m20]))], "")
rec("lin_soc_err_min_20_100", err[m20].min(), "")
rec("lin_soc_err_at_min_20_100", ss[m20][int(np.argmin(err[m20]))], "")
rec("pack_ocv_anchored_at_0", NS * cell(0.0), "V")
# protection levels in SoC on each model
levels = {"uv": sim["bus_protection"]["uv_v"], "eps_safe": sim["bus_protection"]["eps_safe_v"],
          "aocs_safe": sim["bus_protection"]["aocs_safe_v"], "cascade": sim["bus_protection"]["cascade_v"]}
inv = lambda f, v: brentq(lambda s: NS * f(s) - v, 0.0, 1.0) if NS * f(0.0) < v < NS * f(1.0) else float("nan")
for nm, v in levels.items():
    rec(f"soc_{nm}_linear", (v - epsc["soc_0_v"]) / (epsc["soc_100_v"] - epsc["soc_0_v"]), "", f"{v} V")
    rec(f"soc_{nm}_anchored", inv(cell, v), "")
    rec(f"soc_{nm}_b0005", inv(b5, v), "")
# end-of-eclipse OCV after 13.3 % DoD from 90 % on the anchored curve
rec("ocv_pack_90pct_anchored", NS * cell(0.90), "V")
rec("ocv_pack_eclipse_end_anchored", NS * cell(0.90 - 0.1334), "V", "linear model gives 31.36 V")
rec("ocv_pack_eclipse_end_linear", lin(0.90 - 0.1334), "V")
rec("ocv_pack_mean_anchored", NS * np.trapezoid(cell(ss), ss), "V", "28.8 V nominal")
s40 = brentq(lambda s: cell(s) - 4.0, 0.01, 1.0)
rec("ocv_cell_at_4p0_soc", s40, "", "SoC at the recommended 4.0 V/cell")
# energy in the GomSpace recommended window (pack 23.6-32.0 V = 2.95-4.0 V per cell), two bottom definitions
sw = np.linspace(s_c, s40, 4001)
rec("window_energy_loaded_bottom_Wh", NS * 3.5 * np.trapezoid(cell(sw), sw), "Wh", "bottom: 2.95 V at 1.5 A; datasheet 87 Wh")
s295 = brentq(lambda s: cell(s) - 2.95, 0.0, 1.0)
sw = np.linspace(s295, s40, 4001)
rec("window_energy_ocv_bottom_Wh", NS * 3.5 * np.trapezoid(cell(sw), sw), "Wh", "bottom: OCV 2.95 V")
# energy-balance estimate of where 4.0 V must lie for 87 Wh: total 100.8 Wh minus the part below
# the bottom (anchored curve) minus the part above, at a mean of 4.1 V per cell above 4.0 V
sb = np.linspace(0, s_c, 2001)
e_below = NS * 3.5 * np.trapezoid(cell(sb), sb)
rec("energy_below_window_Wh", e_below, "Wh")
rec("s40_implied_by_87Wh", 1 - (NS * 3.5 * 3.6 - e_below - 87.0) / (NS * 3.5 * 4.1), "",
    "assumes 4.1 V mean above 4.0 V")
ss0 = np.linspace(0, s40, 4001)
rec("energy_0_to_4p0_cell_Wh", 3.5 * np.trapezoid(cell(ss0), ss0), "Wh")
rec("mean_ocv_0_to_4p0_V", float(np.mean(cell(ss0))), "V")
rec("energy_0_to_4p0_pack_Wh", NS * 3.5 * np.trapezoid(cell(ss0), ss0), "Wh")
json.dump({"numbers": out, "curves": {"soc": ss.tolist(), "anchored": (NS * cell(ss)).tolist(),
                                       "linear": lin(ss).tolist(), "b0005": (NS * b5(ss)).tolist()}},
          open(HERE / "out" / "ch06_ocv_compare.json", "w"), indent=1)
