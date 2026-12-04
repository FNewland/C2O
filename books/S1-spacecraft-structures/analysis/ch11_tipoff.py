#!/usr/bin/env python3
"""S1 Ch. 11 -- WE 11.5: separation tip-off and detumble time.

Tip-off: EXOpod Nova UM section 2.5 (below 10 deg/s) against the simulator's 14 deg/s
(aocs.yaml B-dot sweep comment; E-16). Angular momentum with the configured (stowed) inertia;
lower bound on the B-dot time from the magnetorquer authority m_max |B| (aocs.yaml
max_dipole_am2 = 1.6 A m^2, |B| = 30 uT as in the aocs.yaml comment); the configured sweep
result (4322 s from 14 deg/s to the 0.5 deg/s exit guard) gives an effective exponential
time constant used to scale to 10 deg/s, and the idealised constant I/(k |B|^2) = 400 s is
shown for comparison. Writes analysis/out/ch11_tipoff.json.
"""
from __future__ import annotations

import math

import numpy as np

from ch09_psd import load, save

DEG = math.pi / 180


def main():
    a = load("subsystems/aocs.yaml")
    I = np.array(a["mass_properties"]["inertia_kgm2"], float)
    Id = np.diag(I)
    m_max = float(a["magnetorquers"]["max_dipole_am2"]) if "magnetorquers" in a else 1.6
    k = float(a["magnetorquers"]["bdot_gain_am2_per_tps"]) if "magnetorquers" in a else 5.0e5
    B = 30e-6
    def find(d, key):
        if isinstance(d, dict):
            for kk, vv in d.items():
                if kk == key:
                    return vv
                r = find(vv, key)
                if r is not None:
                    return r
        return None
    t_sweep_14 = 4322.0                           # aocs.yaml comment (B-dot sweep result)
    w_exit = float(find(a, "detumble_exit_rate_dps"))
    orb = load("orbit.yaml")
    alt = 513.0e3
    T_orb = 2 * math.pi * math.sqrt((6378.137e3 + alt)**3 / 3.986004418e14)
    tau_eff = t_sweep_14 / math.log(14.0 / w_exit)
    tau_ideal = Id.max() / (k * B**2)
    out = {"I_diag": Id.tolist(), "m_max": m_max, "k_bdot": k, "B_T": B, "tau_eff_s": tau_eff,
           "tau_ideal_s": tau_ideal, "w_exit_dps": w_exit, "T_orbit_s": T_orb}
    for w0 in (10.0, 14.0):
        H = Id * w0 * DEG                         # about each principal axis
        t_lb = H / (m_max * B)                    # cannot remove momentum faster than full dipole x |B|
        out[f"w{int(w0)}"] = {"H_Nms": H.tolist(), "H_max_Nms": float(H.max()),
                              "t_lower_bound_s": t_lb.tolist(), "t_lb_max_s": float(t_lb.max()),
                              "t_scaled_eff_s": tau_eff * math.log(w0 / w_exit),
                              "t_ideal_s": tau_ideal * math.log(w0 / w_exit),
                              "orbits_eff": tau_eff * math.log(w0 / w_exit) / T_orb}
    out["saving_s"] = out["w14"]["t_scaled_eff_s"] - out["w10"]["t_scaled_eff_s"]
    save("ch11_tipoff", out)
    return out


if __name__ == "__main__":
    r = main()
    print({k: v for k, v in r.items()})
