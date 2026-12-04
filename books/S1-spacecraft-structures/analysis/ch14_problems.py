#!/usr/bin/env python3
"""S1 Ch. 14 -- problem answers and in-text checks (k_theta identifiability scan, wing inertia check)."""
import json, math, subprocess, sys, importlib.util
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
spec = importlib.util.spec_from_file_location("c14", HERE / "ch14_correlation.py"); c14 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c14)
corr = c14.main()
r = {}
a = np.array([1, 2, 3.0]); t = np.array([1.1, 1.9, 3.2]); o = np.array([1, 0, -1 / 3])
mac = lambda x, y: (x @ y) ** 2 / ((x @ x) * (y @ y))
r["P1"] = {"mac1": mac(a, t), "mac2": mac(a, o)}
def f1(k1, m1=10.0, m2=1.1, k2=3.9e6):
    K = np.array([[k1 + k2, -k2], [-k2, k2]]); M = np.diag([m1, m2])
    return math.sqrt(eigh(K, M, eigvals_only=True)[0]) / (2 * math.pi)
k1u = brentq(lambda k: f1(k) - 250.0, 1e6, 4e7)
r["P3"] = {"f1_model": f1(4.0e7), "k1_updated": k1u, "scale": k1u / 4.0e7}
r["P5"] = {"no_load_change": 1.15 * 1.2 - 1, "load_up_8pct": 1.15 * 1.2 / 1.08 - 1}
r["P8"] = {"tau": 1 / (0.004 * 2 * math.pi * 1.36), "t3": 3 / (0.004 * 2 * math.pi * 1.36)}
# identifiability scan: vary k_t scale with the other three at their updated values
up = corr["update_scale"]; ft = np.array(corr["f_test"])
scan = []
for s in (0.05, 0.1, 0.161, 0.2, 0.4, 1.0, 2.0, 5.0):
    sc = dict(up); sc["k_t"] = s
    K, M, *_ = c14.build(sc); f, _ = c14.modes(K, M, 5)
    scan.append({"k_t_scale": s, "rms_resid_pct": float(100 * np.sqrt(np.mean(((f - ft) / ft) ** 2))), "max_abs_dev_pct": float(100 * np.max(np.abs((f - ft) / ft)))})
r["k_t_scan"] = scan
# wing inertia about the spacecraft Z axis times alpha (same-order check on the root moment)
h = json.loads((OUT / "ch14_handover.json").read_text())
r0, r1, m = 0.113, 0.113 + 0.418, 1.07
I_ax = m * (r1**3 - r0**3) / (3 * (r1 - r0))
r["wing_I_about_Z_axis"] = I_ax; r["wing_torque_mNm"] = 1e3 * I_ax * h["alpha_max_z_rad_s2"]
OUT.joinpath("ch14_problems.json").write_text(json.dumps(r, indent=2, default=float))
print(json.dumps(r, indent=1, default=float))
