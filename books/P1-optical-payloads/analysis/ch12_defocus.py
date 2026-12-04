#!/usr/bin/env python3
"""P1 Ch. 12 -- thermal defocus of the EOSAT-1 lens and the focus budget.

  D1  Focus budget at 443 nm: depth of focus +-2 lambda N^2 (H4) shared by RSS
      among focus setting, launch shift, detector flatness, residual field
      curvature and a thermal remainder.
  D2  Defocus per kelvin  dz/dT = f (alpha_barrel - kappa_lens) for three barrel
      materials and a stated lens thermal focal coefficient [ASSUMPTION].
  D3  The athermalisation requirement: the largest residual coefficient
      |alpha_b - kappa| for which the predicted imager temperature swing
      (S2, Spacecraft Thermal Control, Ch. 8: +10.9 to +37.9 C) stays inside the
      thermal remainder with focus set at mid-range.  Independent of kappa.
Checks: dimensional (mm x 1/K x K = mm); D2 for alpha_b = kappa gives zero;
D1 RSS recombines to the depth of focus exactly.
Writes ch12_defocus.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
pay = yaml.safe_load(open(REPO / "sim/configs/eosat1/subsystems/payload.yaml", encoding="utf-8"))
F_MM = float(pay["focal_length_mm"])
N = 2.8                                    # X-02
BANDS = [443, 560, 665, 865]
dof = {b: 2 * (b * 1e-3) * N ** 2 for b in BANDS}   # um, +-

# D1 budget items (um, 1 sigma-equivalent half-range) [ASSUMPTIONS except focus set]
TUR = 4.0
items = {"focus setting (test, DoF/TUR, Ch. 13)": dof[443] / TUR,
         "launch shift [ASSUMPTION]": 2.0,
         "detector flatness and tilt over 45 mm [ASSUMPTION]": 3.0,
         "residual field curvature [ASSUMPTION]": 2.0}
fixed = math.sqrt(sum(v * v for v in items.values()))
thermal = math.sqrt(dof[443] ** 2 - fixed ** 2)
check = math.sqrt(fixed ** 2 + thermal ** 2)

# D2 materials [ASSUMPTION: typical handbook CTE, ppm/K]
CTE = {"aluminium 6061": 23.6, "titanium Ti-6Al-4V": 8.6, "Invar 36": 1.3}
# lens focal coefficient from the Ch. 4 WE 4.4 singlet glass (n 1.517, alpha_g 7.1e-6, dn/dT 1.7e-6) [ASSUMPTION]
N_G, ALPHA_G, DNDT = 1.517, 7.1, 1.7                 # -, ppm/K, ppm/K
KAPPA = ALPHA_G - DNDT / (N_G - 1)                   # ppm/K = -gamma of Ch. 4
T_LO, T_HI = 10.9, 37.9                    # S2 Ch. 8 imager node range
T_SET = 0.5 * (T_LO + T_HI)
half_swing = 0.5 * (T_HI - T_LO)
d2 = {}
for m, a in CTE.items():
    rate = F_MM * 1e3 * (a - KAPPA) * 1e-6        # um/K
    d2[m] = {"CTE_ppm_per_K": a, "defocus_um_per_K": round(rate, 3),
             "defocus_at_half_swing_um": round(abs(rate) * half_swing, 2),
             "allowed_half_range_K": round(thermal / abs(rate), 1),
             "passes": abs(rate) * half_swing <= thermal}
for kap in (0.0, 6.0, 3.0):
    for m, a in CTE.items():
        rate = F_MM * 1e3 * (a - kap) * 1e-6
        d2[m][f"defocus_at_half_swing_um_kappa{kap:g}"] = round(abs(rate) * half_swing, 2)
residual_max = thermal / (F_MM * 1e3 * half_swing) * 1e6   # ppm/K

ch4_alloc = dof[443] / 2
out = {"D4_ch4_allocation_um": round(ch4_alloc, 3),
       "D4_ti_allowed_halfrange_ch4_alloc_K": round(ch4_alloc / (F_MM * 1e3 * (CTE["titanium Ti-6Al-4V"] - KAPPA) * 1e-6), 1),
       "D4_ti_residual_ppm_per_K": round(CTE["titanium Ti-6Al-4V"] - KAPPA, 2),
       "dof_um": {b: round(v, 2) for b, v in dof.items()},
       "D1_budget_um": {k: round(v, 2) for k, v in items.items()},
       "D1_fixed_rss_um": round(fixed, 2), "D1_thermal_remainder_um": round(thermal, 2),
       "D1_check_recombined_um": round(check, 3),
       "D2_kappa_ppm_per_K": round(KAPPA, 3), "D2": d2,
       "D3_imager_range_C": [T_LO, T_HI], "D3_focus_set_C": T_SET, "D3_half_swing_K": half_swing,
       "D3_max_residual_coefficient_ppm_per_K": round(residual_max, 2),
       "D2_check_matched_barrel_um_per_K": F_MM * 1e3 * (KAPPA - KAPPA) * 1e-6}
with open(HERE / "ch12_defocus.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
