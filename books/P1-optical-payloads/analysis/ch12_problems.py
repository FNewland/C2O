#!/usr/bin/env python3
"""P1 Ch. 12 -- numerical answers to the end-of-chapter problems.
Reuses the functions of the other ch12 scripts where possible. Writes ch12_problems.json."""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
T0 = 273.15
ans = {}

# P12.1 COP needed: 27 K lift, 2 W load; (a) physical G 0.05 W/K, (b) configured UA 0.833 W/K
dT, tc = 27.0, -15.0 + T0
carnot = tc / dT
for lab, G in (("a_G0.05", 0.05), ("b_UA0.833", 100 / 120)):
    q = G * dT + 2.0
    ans[f"P12.1{lab}"] = {"heat_W": round(q, 2), "COP_with_15W": round(q / 15.0, 3),
                          "fraction_of_carnot": round(q / 15.0 / carnot, 4)}

# P12.2 baffle for 30 deg (front element from ch12_baffle.json, half FOV 14.928 deg)
hf = math.radians(14.928); Df = json.load(open(HERE / 'ch12_baffle.json'))['D_front_mm']
L30 = Df / (math.tan(math.radians(30)) - math.tan(hf))
ans["P12.2"] = {"L_mm": round(L30, 1), "aperture_mm": round(Df + 2 * L30 * math.tan(hf), 1),
                "fits_98.3mm_width": Df + 2 * L30 * math.tan(hf) <= 98.3}

# P12.3 deposit for 1 % loss at 443 nm, k = 0.01 and k = 0.003
for k in (0.01, 0.003):
    t = -math.log(0.99) * 443 / (4 * math.pi * k)
    ans[f"P12.3_k{k:g}"] = {"thickness_nm": round(t, 1), "ng_per_cm2_at_1g_cm3": round(t * 100, 0)}

# P12.4 minimum fn so that a 1.5 g sine input to 100 Hz gives <= 2.0 g response, Q = 10
zeta = 1 / (2 * 10.0)
def trans(r):
    return math.sqrt((1 + (2 * zeta * r) ** 2) / ((1 - r * r) ** 2 + (2 * zeta * r) ** 2))
target = 2.0 / 1.5
lo, hi = 0.01, 0.99          # r = f/fn below resonance
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if trans(mid) > target:
        hi = mid
    else:
        lo = mid
r_max = 0.5 * (lo + hi)
ans["P12.4"] = {"r_max": round(r_max, 4), "fn_min_Hz": round(100.0 / r_max, 1),
                "check_transmissibility": round(trans(r_max), 4)}

# P12.6 dark signal ratio uncooled (+11.5) to setpoint (-15), doubling 6 K and 8 K
for td in (6.0, 8.0):
    r = 2 ** (26.5 / td)
    shot = math.sqrt(200 * r / 244.0)
    ans[f"P12.6_Td{td:g}"] = {"ratio": round(r, 1), "uncooled_dark_shot_e": round(shot, 2),
                              "below_quarter_read": shot < 6.25}

# P12.7 thermal remainder if launch shift is 4 um instead of 2 um
dof = 2 * 0.443 * 2.8 ** 2
fixed = math.sqrt((dof / 4) ** 2 + 4.0 ** 2 + 3.0 ** 2 + 2.0 ** 2)
rem = math.sqrt(max(dof ** 2 - fixed ** 2, 0.0))
ans["P12.7"] = {"dof_um": round(dof, 2), "fixed_rss_um": round(fixed, 2), "thermal_remainder_um": round(rem, 2),
                "max_residual_ppm_per_K_over_13.5K": round(rem / (84.5e3 * 13.5) * 1e6, 2)}

# P12.8 Ti feet, 120 mm baseline, 20 mm feet, 0.25 IFOV
ifov = 5.5e-6 / 84.5e-3
ans["P12.8"] = {"allowed_dT_K": round(0.25 * ifov * 0.120 / (8.6e-6 * 0.020), 1)}

with open(HERE / "ch12_problems.json", "w", encoding="utf-8") as f:
    json.dump(ans, f, indent=2)
print(json.dumps(ans, indent=2))
