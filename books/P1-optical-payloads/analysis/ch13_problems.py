#!/usr/bin/env python3
"""P1 Ch. 13 -- numerical answers to the end-of-chapter problems. Writes ch13_problems.json."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(HERE))
import importlib
tu = importlib.import_module("ch13_test_uncertainty")      # reruns U1-U6 (deterministic seed)

ans = {}
# P13.1 collimator focal length for a 50 um and a 100 um slit
for slit in (50e-3, 100e-3):
    ans[f"P13.1_slit{slit*1e3:g}um"] = round(84.5 * slit / 5.5e-3, 1)

# P13.3 pass/fail at 865 nm: measured 0.275, collimator 0.9073 (lambda/20), rel sigmas 2 % and 1 %
m_meas, m_coll = 0.275, tu.out["U3"]["865"]["mtf_with_lambda20_rms"]
uut = m_meas / m_coll
sig = math.sqrt(0.02 ** 2 + 0.01 ** 2)
req = tu.REQ
lim = req * (1 + 2 * sig)
ans["P13.3"] = {"uut": round(uut, 4), "rel_sigma": round(sig, 4), "acceptance_limit": round(lim, 4),
                "pass_guard_banded": uut >= lim, "pass_without_guard": uut >= req, "requirement": round(req, 4)}

# P13.5 sphere stability
ans["P13.5"] = {"stability_pct": 0.125}

# P13.6 pixels for 0.5 % relative precision of one variance estimate
M = 2 / 0.005 ** 2 + 1
ans["P13.6"] = {"pixels": int(math.ceil(M)), "lines_of_8192": int(math.ceil(M / 8192))}

# P13.7 through-focus with doubled MTF noise
rng = np.random.default_rng(7)
pos = np.array(tu.out["U2"]["positions_um"])
lam = 443e-6
s = tu.NYQ * lam * tu.N
clean = np.array([tu.DET * tu.AB * tu.otf(s, (p - 1.3) * 1e-3 / (8 * tu.N ** 2 * lam)) for p in pos])
est = []
for _ in range(4000):
    y = clean + rng.normal(0, 0.010, pos.size)
    c2, c1, _ = np.polyfit(pos, y, 2)
    est.append(-c1 / (2 * c2))
ans["P13.7"] = {"sigma_focus_um_noise0.010": round(float(np.std(est)), 3),
                "ratio_to_0.005_case": round(float(np.std(est)) / tu.out["U2"]["sigma_estimate_um"], 2)}

# P13.8 smallest focus shift detectable after vibration (2 sigma, two independent determinations)
ans["P13.8"] = {"detectable_um": tu.out["U2"]["detectable_shift_2sigma_two_measurements_um"]}

# P13.2 TVAC plateaus (GEVS protoflight on S2 range) for reference
ans["P13.2"] = tu.out["U6"]["gevs"]
with open(HERE / "ch13_problems.json", "w", encoding="utf-8") as f:
    json.dump(ans, f, indent=2)
print(json.dumps(ans, indent=2))
