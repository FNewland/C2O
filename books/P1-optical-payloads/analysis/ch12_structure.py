#!/usr/bin/env python3
"""P1 Ch. 12 -- structural and alignment interface of the EOSAT-1 imager.

Uses the C2O tool tools/testlevels (T5) for the random levels and Miles'
equation, so the numbers agree with S1 and V1.

  S1  Protoflight random level from the SpaceX rideshare MPE (GEVS margin and
      workmanship envelope); check against the series-baseline 8.19 grms.
  S2  Response of the 1.1 kg imager on its mount at fn = 100, 200, 300 Hz
      (S1 E-13 target 300 Hz), Q = 10 [ASSUMPTION]: Miles grms, exact SDOF
      integral (second route), 3-sigma acceleration and equivalent static
      load; compared with the 17 g lateral quasi-static load.
  S3  Line-of-sight stability: tilt produced by a differential expansion
      between two mount feet on a baseline, against an allocation of 0.25
      IFOV; the allowable foot-to-foot temperature difference for aluminium
      and titanium feet.
Writes ch12_structure.json.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools/testlevels/src"))
sys.path.insert(0, str(REPO / "tools/c2o_core/src"))
import c2o_testlevels as tl                               # noqa: E402

env = yaml.safe_load(open(REPO / "tools/testlevels/examples/eosat1/spx_rpug_v11_environment.yaml",
                          encoding="utf-8"))
pay = yaml.safe_load(open(REPO / "sim/configs/eosat1/subsystems/payload.yaml", encoding="utf-8"))
G0 = 9.80665
M_IMG = 1.1                                     # kg, tcs.yaml payload node
Q = 10.0                                        # [ASSUMPTION]

mpe = tl.as_psd(env["random_mpe"]["breakpoints"])
pf = tl.random_level(env["random_mpe"]["breakpoints"], "protoflight", "gevs")
s1 = {"mpe_grms": round(mpe.grms(), 2), "protoflight_grms": round(pf.grms, 2),
      "protoflight_margin_dB": pf.margin_db, "protoflight_duration_s": pf.duration_s,
      "workmanship_enveloped": pf.workmanship_floor, "workmanship_governs_hz": [list(b) for b in pf.workmanship_bands_hz]}

s2 = {}
for fn in (100.0, 200.0, 300.0):
    g_m = tl.miles(pf.psd, fn, Q)
    g_x = tl.sdof_grms(pf.psd, fn, Q)
    a3 = 3 * g_m
    s2[f"{fn:g}"] = {"asd_g2_per_Hz": round(float(pf.psd(fn)), 4), "miles_grms": round(g_m, 2),
                     "sdof_exact_grms": round(g_x, 2), "three_sigma_g": round(a3, 1),
                     "equivalent_static_N": round(M_IMG * G0 * a3, 0)}
s2["quasi_static_lateral_N"] = round(M_IMG * G0 * env["quasi_static"]["lateral_g"], 0)

ifov = pay["pixel_pitch_um"] * 1e-6 / (pay["focal_length_mm"] * 1e-3)
alloc = 0.25 * ifov
BASE = 0.080                                    # m between feet [ASSUMPTION]
LEG = 0.020                                     # m foot height [ASSUMPTION]
dz_allow = alloc * BASE
cte = {"aluminium 6061": 23.6e-6, "titanium Ti-6Al-4V": 8.6e-6}
s3 = {"IFOV_urad": round(ifov * 1e6, 2), "allocation_urad": round(alloc * 1e6, 2),
      "baseline_mm": BASE * 1e3, "foot_height_mm": LEG * 1e3,
      "allowed_differential_um": round(dz_allow * 1e6, 3)}
for k, a in cte.items():
    per_k = a * LEG                             # m/K of one foot
    s3[k] = {"um_per_K": round(per_k * 1e6, 3), "allowed_dT_K": round(dz_allow / per_k, 1),
             "tilt_urad_per_K": round(per_k / BASE * 1e6, 2)}
out = {"mass_kg": M_IMG, "Q": Q, "S1": s1, "S2": s2, "S3": s3}
with open(HERE / "ch12_structure.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
