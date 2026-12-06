#!/usr/bin/env python3
"""S5 Ch 11: collision-avoidance burn sizing for EOSAT-1.

Clohessy-Wiltshire (CW) displacement of the primary at time t after an impulsive burn on a circular
orbit (x radial, y along-track):
  tangential dv:  x = (2 dv/n)(1 - cos nt),  y = (dv/n)(4 sin nt - 3 n t)
  radial dv:      x = (dv/n) sin nt,         y = (2 dv/n)(cos nt - 1)
At whole orbits |y| = 3 dv t; at half orbits x = 4 dv/n (tangential).
Checks: numerical integration of burned and unburned orbits, two-body and with J2 (DOP853, rtol 1e-12).
Run: python3 -I ch11_cam_sizing.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, RE, J2, ARC_S, former_prop, iodine, sinc, tle_elements, dump

prop = former_prop()     # former monopropellant module, for the comparison in the text
io = iodine()            # live iodine baseline
tle = tle_elements()
T = tle["period_s"]
n = 2 * math.pi / T
a = (MU / n**2) ** (1 / 3)
inc = math.radians(tle["inc_deg"])
out = {"T_s": T, "n": n, "a_m": a}
d_target = 500.0
dv1 = d_target / (3 * T)
out["dv_500m_1orbit_mm_s"] = dv1 * 1e3
out["dv_500m_2orbit_mm_s"] = d_target / (3 * 2 * T) * 1e3
out["dv_500m_3orbit_mm_s"] = d_target / (3 * 3 * T) * 1e3
# iodine baseline: firing time, arc angle and the radial-effect efficiency sinc(phi) of the arc
def fire(dv):
    t = io["m0"] * dv / io["F"]
    phi = math.pi * t / T
    return {"dv_mm_s": dv * 1e3, "t_s": t, "t_min": t / 60, "arc_deg": 2 * math.degrees(phi),
            "frac_of_20min_arc": t / ARC_S, "eta_radial": sinc(phi),
            "iodine_g": 1e3 * io["m0"] * (1 - math.exp(-dv / io["ve"]))}
out["iodine"] = {"29p4": fire(dv1), "41p0": fire(0.0410), "17p0": fire(0.0170), "100": fire(0.100)}
# former baseline (0.33 N blowdown)
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
f_eol = prop["thrust_bol_n"] * prop["tank_pressure_eol_bar"] / prop["tank_pressure_bol_bar"]
out["former"] = {"burn_time_bol_s": m_wet * dv1 / prop["thrust_bol_n"],
                 "burn_time_eol_s": prop["sc_dry_mass_kg"] * dv1 / f_eol,
                 "impulse_bits_bol": dv1 / (prop["thrust_bol_n"] * 0.10 / m_wet),
                 "burn_0p1_s": m_wet * 0.1 / prop["thrust_bol_n"]}
# half-orbit radial displacement for a 350 m raise (Aeolus-style) and dv for it
out["dv_350m_radial_halforbit_mm_s"] = 350.0 * n / 4 * 1e3


def acc(t, y, j2):
    r = y[:3]; rn = np.linalg.norm(r)
    g = -MU * r / rn**3
    if j2:
        z2 = (r[2] / rn) ** 2
        f = 1.5 * J2 * MU * RE**2 / rn**5
        g = g + f * np.array([r[0] * (5 * z2 - 1), r[1] * (5 * z2 - 1), r[2] * (5 * z2 - 3)])
    return np.concatenate([y[3:], g])


def sep_after(dv, tf, j2):
    # circular state at the ascending node, inclined
    r0 = np.array([a, 0, 0.0])
    vc = math.sqrt(MU / a)
    v0 = vc * np.array([0, math.cos(inc), math.sin(inc)])
    yA = np.concatenate([r0, v0])
    yB = np.concatenate([r0, v0 * (1 + dv / vc)])
    sA = solve_ivp(acc, (0, tf), yA, args=(j2,), method="DOP853", rtol=1e-12, atol=1e-6)
    sB = solve_ivp(acc, (0, tf), yB, args=(j2,), method="DOP853", rtol=1e-12, atol=1e-6)
    d = sB.y[:3, -1] - sA.y[:3, -1]
    rA = sA.y[:3, -1]; vA = sA.y[3:, -1]
    R = rA / np.linalg.norm(rA); N = np.cross(rA, vA); N /= np.linalg.norm(N); Tt = np.cross(N, R)
    return {"total_m": float(np.linalg.norm(d)), "radial_m": float(d @ R),
            "along_m": float(d @ Tt), "normal_m": float(d @ N)}


out["check_1orbit_2body"] = sep_after(dv1, T, False)
out["check_1orbit_J2"] = sep_after(dv1, T, True)
out["check_halforbit_2body"] = sep_after(dv1, T / 2, False)
out["cw_halforbit"] = {"x_m": 2 * dv1 / n * 2, "y_m": dv1 / n * (4 * math.sin(math.pi) - 3 * math.pi)}
# table for figure 11.3: along-track separation at whole orbits up to 1 day for 10..100 mm/s
tab = {}
for dvmm in (10, 30, 100):
    tab[dvmm] = {k: 3 * dvmm * 1e-3 * k * T for k in (1, 2, 5, 15)}
out["table_alongtrack_m"] = tab
out["check_15orbit_J2_29mm"] = sep_after(dv1, 15 * T, True)
out["cw_15orbit_29mm_m"] = 3 * dv1 * 15 * T
dump("ch11_cam_sizing", out)
print(json.dumps(out, indent=1))
