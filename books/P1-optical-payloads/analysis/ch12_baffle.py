#!/usr/bin/env python3
"""P1 Ch. 12 -- external baffle length and Sun/Earth exclusion angles.

  B1  Front-element diameter of the wide-field lens from the entrance pupil
      (X-02) and an assumed pupil depth behind the front vertex.
  B2  Earth disc angular radius from 513 km, with and without a 100 km
      atmosphere: the smallest Sun angle from the nadir boresight while the
      Sun is above the limb.
  B3  Length of a straight cylindrical baffle that keeps direct sunlight off
      the front element for exclusion angles 30, 45, 60 deg and the limb
      angle:  L = D_front / (tan theta_s - tan theta_half), derived in the
      text.  Check: brute-force ray sampling in the plane of incidence.
Writes ch12_baffle.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim/configs/eosat1"
pay = yaml.safe_load(open(CFG / "subsystems/payload.yaml", encoding="utf-8"))
orb = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))

f = float(pay["focal_length_mm"])
half_fov = math.degrees(math.atan(pay["pixels_across_track"] * pay["pixel_pitch_um"] * 1e-3 / 2 / f))
D_EP = f / 2.8                       # X-02
_lay = json.load(open(HERE / "ch03_first_order.json"))["layout"]
DEPTH = float(_lay["ep_from_L1"])    # mm, entrance pupil behind the front group (Ch. 3 paraxial layout)
D_front = D_EP + 2 * DEPTH * math.tan(math.radians(half_fov))
Re, h = float(orb["earth_radius_km"]), float(orb["altitude_km"])
rho = math.degrees(math.asin(Re / (Re + h)))
rho_atm = math.degrees(math.asin((Re + 100) / (Re + h)))

def L_req(theta_s: float) -> float:
    return D_front / (math.tan(math.radians(theta_s)) - math.tan(math.radians(half_fov)))

def brute(theta_s: float, L: float, n: int = 4001) -> bool:
    """True if any ray at theta_s passes the baffle aperture and lands on the lens."""
    r_f = D_front / 2
    r_a = r_f + L * math.tan(math.radians(half_fov))
    xs = np.linspace(-r_a, r_a, n)                 # entry points across the aperture
    x_lens = xs - L * math.tan(math.radians(theta_s))
    return bool(np.any(np.abs(x_lens) <= r_f))

b3 = {}
for th in (30.0, 45.0, 60.0, round(rho, 2)):
    L = L_req(th)
    b3[f"{th:g}"] = {"L_mm": round(L, 1), "aperture_diameter_mm": round(D_front + 2 * L * math.tan(math.radians(half_fov)), 1),
                     "brute_lit_at_0.99L": brute(th, 0.99 * L), "brute_lit_at_1.01L": brute(th, 1.01 * L)}
plan = yaml.safe_load(open(CFG / "planning/planner.yaml", encoding="utf-8"))
roll = float(plan["imaging"]["max_off_nadir_deg"])
th_roll = rho - roll
b4 = {"max_roll_deg": roll, "sun_min_angle_rolled_deg": round(th_roll, 2),
      "L_for_rolled_case_mm": round(L_req(th_roll), 1),
      "aperture_rolled_mm": round(D_front + 2 * L_req(th_roll) * math.tan(math.radians(half_fov)), 1),
      "ch03_ca_L1_mm": round(float(_lay["ca_L1"]), 1),
      "exclusion_for_25mm_deg": round(math.degrees(math.atan(D_front / 25.0 + math.tan(math.radians(half_fov)))), 1)}
out = {"B4_roll": b4, "half_fov_deg": round(half_fov, 3), "D_entrance_pupil_mm": round(D_EP, 1),
       "pupil_depth_mm": DEPTH, "D_front_mm": round(D_front, 1),
       "earth_disc_radius_deg": round(rho, 2), "earth_disc_radius_with_100km_atm_deg": round(rho_atm, 2),
       "B3": b3, "envelope_length_mm": 176.5}
with open(HERE / "ch12_baffle.json", "w", encoding="utf-8") as fo:
    json.dump(out, fo, indent=2)
print(json.dumps(out, indent=2))
