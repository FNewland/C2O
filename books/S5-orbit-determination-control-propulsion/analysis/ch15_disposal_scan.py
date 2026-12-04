#!/usr/bin/env python3
"""S5 Ch 15 -- disposal dv and residual lifetime against target perigee (data for Figure 15.1).

Uses the integrator and scenarios of ch15_disposal.py. Run: python3 -I ch15_disposal_scan.py
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch09_common as C  # noqa: E402
import ch15_disposal as D  # noqa: E402

hp = [330.0, 350.0, 370.0, 390.0, 410.0, 430.0, 450.0, 470.0, 490.0, 513.0]
out = {"hp_km": hp, "dv": [D.dv_perigee(h) for h in hp]}
for k in ("exp_mean", "exp_min", "msis_F70", "msis_cycle_nominal", "msis_cycle_weak"):
    fn, t0 = D.SCEN[k]
    out[k] = [D.life_ecc(h, 513.0, D.L.B_CFG, fn, t0) for h in hp]
    print(k, [round(x, 2) for x in out[k]])
C.dump("ch15_disposal_scan", out)
