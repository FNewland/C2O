#!/usr/bin/env python3
"""S3 ch. 5 -- inverse array sizing for EOSAT-1 (WE5.2) and the nomograph (Fig. 5.4).

D1 sizing chain (D1 sect. 9.2, Steps 2-4) written for a body + tracked-wing
spacecraft whose plane-of-array constant K already contains the temperature,
MPPT, harness, inherent and age factors (eps.yaml array_losses), so that the
sunlit path efficiency is 1 and the eclipse path efficiency is the battery's
coulombic efficiency (charge 0.94 x discharge 1.0, eps.yaml):

  P_SA,sun = P_sun + P_ecl t_ecl / (eta_ecl t_sun)          (array power needed in sunlight)
  A_wing   = (P_SA,sun - P_body,sun) / (K_EOL cos beta)     (tracked wings)

where P_body,sun is the sunlit-arc average of the body faces.  Checked by the
forward route: generation with A_wing equals load + eclipse recharge loss.
Writes analysis/out/ch05_inverse_sizing.json.
"""
from __future__ import annotations

import json
import math

import numpy as np

import ch05_orbit_power as op

eps = op.eps
ETA_ECL = eps["battery"]["charge_efficiency"] * eps["battery"]["discharge_efficiency"]
T = op.T_MIN
LOADS = {"nominal": 22.9, "nominal_imaging": 26.5}   # W, power_budget.py EOL (O1 number log)

out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}
    print(f"{k:<46s} {v:>10.4g} {unit:<5s} {note}")


def wing_area(P_load, beta, f, K):
    t_e = f * T
    t_s = T - t_e
    p_sa = P_load + P_load * t_e / (ETA_ECL * t_s)
    _, body_avg = op.gen_closed_track(beta, f, K)
    body_sun = body_avg / (1 - f)
    return (p_sa - body_sun) / (K * math.cos(math.radians(beta))), p_sa, body_sun


for case, (b, f) in op.CASES.items():
    for load_name, P in LOADS.items():
        A, p_sa, body_sun = wing_area(P, b, f, op.K_EOL)
        tag = f"{case}_{load_name}"
        rec(f"PSA_sun_{tag}", p_sa, "W", f"beta {b:.2f}, f {f:.4f}")
        rec(f"body_sun_avg_{tag}", body_sun, "W")
        rec(f"A_wing_req_{tag}", A, "m2", "both wings together")
        rec(f"A_ratio_cfg_{tag}", 0.240 / A, "", "configured / required")
        # forward check: orbit-average generation with A equals load + recharge loss
        g, _ = op.gen_closed_track(b, f, op.K_EOL, wing_area=A)
        need = P + P * f * T * (1 / ETA_ECL - 1) / T
        rec(f"fwd_check_{tag}", g - need, "W", "should be 0")

# Sun-pointing upper bound: wings at normal incidence, no body help
rec("A_wing_req_beta0_nobody_imaging", (LOADS["nominal_imaging"] * (1 + op.F_ECL / ((1 - op.F_ECL) * ETA_ECL))) / op.K_EOL, "m2",
    "limiting case: cos beta = 1, body faces ignored, longest eclipse")

# Nomograph data: required total wing area vs orbit-average load, for |beta| 0..60, EOL and BOL
loads = np.linspace(10, 60, 51)
nomo = {}
for beta in (0, 20.6, 30.7, 45, 60):
    # eclipse fraction for this beta from the same cylindrical model as 00_baseline
    f = op._B00.eclipse_fraction(math.radians(beta))
    for life, K in (("EOL", op.K_EOL), ("BOL", op.K_BOL)):
        nomo[f"{beta}_{life}"] = {"f": f, "A": [wing_area(P, -beta, f, K)[0] for P in loads]}
out["nomograph"] = {"loads": loads.tolist(), "series": nomo}
# largest load the configured 0.240 m2 supports with zero margin, worst beta EOL
lo, hi = 10.0, 80.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if wing_area(mid, op.BETA_WORST, op.F_WORST, op.K_EOL)[0] > 0.240:
        hi = mid
    else:
        lo = mid
rec("P_load_max_cfg_worst_EOL", lo, "W", "orbit-average load at which 0.240 m2 is just enough")
lo, hi = 10.0, 80.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if wing_area(mid, op.BETA_ECL, op.F_ECL, op.K_EOL)[0] > 0.240:
        hi = mid
    else:
        lo = mid
rec("P_load_max_cfg_ecl_EOL", lo, "W")

json.dump(out, open(op.HERE / "out" / "ch05_inverse_sizing.json", "w"), indent=1)
