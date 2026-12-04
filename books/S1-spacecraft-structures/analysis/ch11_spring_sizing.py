#!/usr/bin/env python3
"""S1 Ch. 11 -- WE 11.1: deployment-spring sizing for the EOSAT-1 wing hinges by the
ECSS-E-ST-33-01C Rev.2 motorisation rule (clause 4.7.5.3.1d, Table 4-2):

    T_min = 2 x (1.1 I + 1.2 S + 1.5 HM + 3 FR + 3 HY + 3 HA + 3 HD) + 1.25 T_D + T_L

with theoretical uncertainty factors. Resistive torques are ASSUMPTIONS (stated below,
to be replaced by measurements, which lower FR, HY and HA factors to 1.5 and S to 1.1).
Spring: helical torsion spring, k = E d^4 / (64 D N) per radian; bending stress with the
inner-fibre factor K_i = (4C^2 - C - 1)/(4C(C - 1)). Writes analysis/out/ch11_spring_sizing.json.
"""
from __future__ import annotations

import math

import numpy as np

from ch09_psd import load, save

DEG = math.pi / 180
# ---- resistive torques per hinge LINE (two hinges), N m  [ASSUMPTIONS]
MU, N_RAD, R_PIN = 0.2, 5.0, 1.5e-3       # pin friction coefficient, radial load per hinge, pin radius
FR = 2 * MU * N_RAD * R_PIN               # friction, both hinges of the line
HA_INNER, HA_OUTER = 5.0e-3, 3.0e-3       # harness bending across the fold (inner carries both panels' leads)
HD0, HD_ANGLE = 2.0e-3, 5.0               # adhesion (snubber/stack sticking) over the first 5 deg of travel
S_LATCH, LATCH_ANGLE = 8.0e-3, 5.0        # latch plunger spring opposing motion over the last 5 deg
TRAVEL = {"inner": 90.0, "outer": 180.0}  # deg (representative Z-fold)
M_PANEL, L_PANEL = 0.535, 0.209           # NUMBERS H4.2, geometry.yaml
# ---- spring design (two springs per line), 302 stainless spring wire [ASSUMPTIONS]
E_W, UTS_W, ALLOW_FRAC = 193e9, 1900e6, 0.75
SPRINGS = {"inner": dict(d=1.0e-3, D=8.0e-3, N=8.0, pre_deg=50.0),
           "outer": dict(d=1.0e-3, D=8.0e-3, N=16.0, pre_deg=80.0)}


def tumble_TD():
    """1.25 T_D: inertial torque on a panel at the separation tumble (aocs.yaml B-dot sweep
    starts from 14 deg/s): centrifugal moment about the hinge, worst geometry m w^2 r_cm * d."""
    w = 14.0 * DEG
    r_hinge = 0.113 + L_PANEL           # distance from spin axis to outer hinge region, m (outer panel worst)
    return M_PANEL * w**2 * r_hinge * (L_PANEL / 2)


def tmin_profile(line):
    th = np.linspace(0.0, TRAVEL[line], 721)
    HA = HA_INNER if line == "inner" else HA_OUTER
    HD = np.where(th <= HD_ANGLE, HD0, 0.0)
    S = np.where(th >= TRAVEL[line] - LATCH_ANGLE, S_LATCH, 0.0)
    TD = tumble_TD()
    tmin = 2 * (1.2 * S + 3 * FR + 3 * HA + 3 * HD) + 1.25 * TD
    resist = S + FR + HA + HD + TD          # unfactored resistive torque
    return th, tmin, resist


def spring(line):
    p = SPRINGS[line]
    k1 = E_W * p["d"]**4 / (64 * p["D"] * p["N"])     # per spring, N m/rad
    C = p["D"] / p["d"]
    Ki = (4 * C**2 - C - 1) / (4 * C * (C - 1))
    th = np.linspace(0.0, TRAVEL[line], 721)
    wind = (p["pre_deg"] + TRAVEL[line] - th) * DEG   # wind-up angle remaining
    T = 2 * k1 * wind                                 # two springs per line
    T1max = k1 * wind.max()
    sig = 32 * T1max * Ki / (math.pi * p["d"]**3)
    return {"k_per_spring_Nm_rad": k1, "C": C, "Ki": Ki, "T_line_start_Nm": float(T[0]),
            "T_line_end_Nm": float(T[-1]), "sigma_max_MPa": sig / 1e6,
            "sigma_allow_MPa": ALLOW_FRAC * UTS_W / 1e6, "MoS_stress": ALLOW_FRAC * UTS_W / sig - 1,
            "T_profile": T.tolist()}


def main():
    res = {"inputs": {"FR_Nm": FR, "HA_inner": HA_INNER, "HA_outer": HA_OUTER, "HD0": HD0,
                      "S_latch": S_LATCH, "T_D_Nm": tumble_TD(),
                      "deploy_time_cfg_s": load("subsystems/eps.yaml")["solar_panels"]["wing_deploy_time_s"]}}
    for line in ("inner", "outer"):
        th, tmin, resist = tmin_profile(line)
        sp = spring(line)
        T = np.array(sp.pop("T_profile"))
        mos = T / tmin - 1
        k = int(np.argmin(mos))
        # measured-factor version (Table 4-2 measured column): S 1.1, FR/HY/HA 1.5, HD 3, I 1.1
        HA = HA_INNER if line == "inner" else HA_OUTER
        tmin_meas_end = 2 * (1.1 * S_LATCH + 1.5 * FR + 1.5 * HA) + 1.25 * tumble_TD()
        res[line] = {"travel_deg": TRAVEL[line], "Tmin_max_Nm": float(tmin.max()),
                     "Tmin_end_Nm": float(tmin[-1]), "Tmin_start_Nm": float(tmin[0]),
                     "resist_end_Nm": float(resist[-1]), "spring": sp,
                     "motorisation_margin_min": float(mos[k]), "angle_at_min_deg": float(th[k]),
                     "ratio_end": float(T[-1] / resist[-1]),
                     "Tmin_end_measured_factors_Nm": tmin_meas_end,
                     "theta": th[::8].tolist(), "Tmin": tmin[::8].tolist(), "T": T[::8].tolist(),
                     "resist": resist[::8].tolist()}
    save("ch11_spring_sizing", res)
    return res


if __name__ == "__main__":
    r = main()
    print("inputs", r["inputs"])
    for line in ("inner", "outer"):
        x = r[line]
        print(line, {k: (round(v, 5) if isinstance(v, float) else v) for k, v in x.items() if k not in ("theta", "Tmin", "T", "resist")})
