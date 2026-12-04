#!/usr/bin/env python3
"""S1 Ch. 11 -- WE 11.2: hold-down tie line and nichrome burn-wire release of one wing.

Part A, tie-line preload: the line must keep the stowed stack on its hold-down points under
(i) the 17 g lateral limit load (E-02) on the 1.07 kg wing and (ii) the 3-sigma random
point loads of WE 9.2 (12-point grid, ch09_random_response), with the Phase B design factor
1.5 (KQ KP KM, NUMBERS H6.1) and a separation factor [ASSUMPTION 1.2].
Part B, burn wire: heating of a Ni80Cr20 wire by (1) lumped energy balance without
conduction (upper bound on heating rate) and (2) 1-D transient finite differences along the
wire with both ends held at terminal temperature, radiation to 20 C surroundings.
Inputs are ASSUMPTIONS stated below except the bus voltage range (eps.yaml).
Writes analysis/out/ch11_burnwire.json.
"""
from __future__ import annotations

import json
import math

import numpy as np

from ch09_psd import G0, OUT, load, save

SIGMA_SB = 5.670374419e-8

# ---- Part A
M_WING = 1.07
N_LAT = 17.0
N_PANELS = 2                # two stacked panels per wing load each hold-down point
DESIGN = 1.5                # KQ x KP x KM, Phase B (H6.1)
SEP = 1.2                   # [ASSUMPTION] separation (gapping) factor
LINE_BREAK = 450.0          # [ASSUMPTION] breaking load of the braided UHMWPE line, N
LINE_FOS = 2.0              # [ASSUMPTION] factor on breaking load for a polymer line (creep, knots)

# ---- Part B
D_W = 0.25e-3               # wire diameter, m
L_W = 10.0e-3               # heated length between terminals, m
RHO_E20, ALPHA_R = 1.10e-6, 8.0e-5   # resistivity at 20 C (ohm m) and mean temperature coefficient (1/K)
RHO_M, CP, K_TH, EPS = 8400.0, 450.0, 11.3, 0.7
I_LIM = 1.5                 # constant-current driver setting, A
T_CUT = 250.0               # wire temperature taken to sever the line under tension, C
T0 = 20.0


def part_a():
    """Clamp force needed at each hold-down point of the 12-point grid (Chapter 6 / WE 9.2).
    The tie line is laced through the ten points that are not hinges and holds each with its
    tension [ASSUMPTION: lacing, equal tension at every point]."""
    w = json.load(open(OUT / "ch09_random_response.json"))["we92"]
    n_pts = w["rigid"]["n_pts"]
    f_qs_pt = M_WING * N_LAT * G0 / n_pts                    # uniform share of the stack's 17 g load
    f_rand_pt = N_PANELS * w["rigid"]["F_3sigma_max_N"]       # both panels' 3-sigma loads, in phase
    f_rand_pt_q25 = N_PANELS * w["rigid_Q25"]["F_3sigma_max_N"]
    f_lim = max(f_qs_pt, f_rand_pt)
    p_req = DESIGN * SEP * f_lim
    return {"n_points": n_pts, "n_laced": n_pts - 2, "F_qs_point_N": f_qs_pt, "F_random_3sigma_point_N": f_rand_pt,
            "F_random_3sigma_point_Q25_N": f_rand_pt_q25, "F_limit_governing_N": f_lim,
            "governing": "random" if f_rand_pt > f_qs_pt else "quasi-static",
            "P_required_N": p_req, "P_required_Q25_N": DESIGN * SEP * max(f_qs_pt, f_rand_pt_q25),
            "stack_clamp_total_N": (n_pts - 2) * p_req, "line_break_N": LINE_BREAK,
            "MoS_line": LINE_BREAK / (LINE_FOS * p_req) - 1,
            "MoS_line_Q25": LINE_BREAK / (LINE_FOS * DESIGN * SEP * max(f_qs_pt, f_rand_pt_q25)) - 1}


def resistance(T):
    A = math.pi * D_W**2 / 4
    return RHO_E20 * (1 + ALPHA_R * (T - T0)) * L_W / A


def lumped(I):
    A = math.pi * D_W**2 / 4
    m = RHO_M * A * L_W
    As = math.pi * D_W * L_W
    T, t, dt = T0, 0.0, 1e-4
    while T < T_CUT and t < 60:
        P = I**2 * resistance(T)
        q_rad = EPS * SIGMA_SB * As * ((T + 273.15)**4 - (T0 + 273.15)**4)
        T += (P - q_rad) * dt / (m * CP)
        t += dt
    return {"t_cut_s": t, "R0_ohm": resistance(T0), "P0_W": I**2 * resistance(T0), "m_kg": m}


def fd(I, n=41, t_max=30.0):
    A = math.pi * D_W**2 / 4
    per = math.pi * D_W
    dx = L_W / (n - 1)
    T = np.full(n, T0)
    dt = 0.2 * RHO_M * CP * dx**2 / K_TH
    t, hist = 0.0, []
    t_cut = None
    while t < t_max:
        q_gen = I**2 * RHO_E20 * (1 + ALPHA_R * (T - T0)) / A**2          # W/m^3
        lap = np.zeros(n)
        lap[1:-1] = (T[2:] - 2 * T[1:-1] + T[:-2]) / dx**2
        q_rad = EPS * SIGMA_SB * per / A * ((T + 273.15)**4 - (T0 + 273.15)**4)
        T = T + dt * (K_TH * lap + q_gen - q_rad) / (RHO_M * CP)
        T[0] = T[-1] = T0
        t += dt
        if len(hist) == 0 or t - hist[-1][0] >= 0.01:
            hist.append((t, float(T[n // 2])))
        if t_cut is None and T[n // 2] >= T_CUT:
            t_cut = t
        if t_cut is not None and t > max(3 * t_cut, 2.0):
            break
    # steady state with conduction only (no radiation, constant rho_e): Tmid = T0 + q L^2 / (8 k)
    q0 = I**2 * RHO_E20 / A**2
    return {"t_cut_s": t_cut, "T_mid_end_C": float(T[n // 2]), "T_mid_ss_cond_only_C": T0 + q0 * L_W**2 / (8 * K_TH),
            "hist_t": [h[0] for h in hist], "hist_T": [h[1] for h in hist]}


def main():
    eps_ = load("subsystems/eps.yaml")["battery"]
    v_nom, v_min, v_max = eps_["voltage_nom"], eps_["soc_0_v"], eps_["soc_100_v"]
    res = {"part_a": part_a()}
    lp = lumped(I_LIM)
    res["lumped"] = lp
    res["fd"] = {f"{I:.1f}A": fd(I) for I in (1.0, 1.5, 2.0)}
    R0 = lp["R0_ohm"]
    res["bus"] = {"V_nom": v_nom, "V_min": v_min, "V_max": v_max,
                  "I_unlimited_nom_A": v_nom / R0, "I_unlimited_min_A": v_min / R0, "I_unlimited_max_A": v_max / R0,
                  "P_linear_regulator_nom_W": (v_nom - I_LIM * R0) * I_LIM,
                  "duty_pwm_for_I_lim_rms": (I_LIM * R0 / v_nom)**2 * 0 + (I_LIM / (v_nom / R0))**2,
                  "E_per_firing_J_at_t_cut": I_LIM**2 * R0 * res["fd"]["1.5A"]["t_cut_s"]}
    res["diffusion_time_5mm_s"] = (L_W / 2)**2 / (K_TH / (RHO_M * CP))
    res["lumped_rate0_K_s"] = lp["P0_W"] / (lp["m_kg"] * CP)
    res["inputs"] = {"D_w": D_W, "L_w": L_W, "rho_e20": RHO_E20, "I_lim": I_LIM, "T_cut": T_CUT, "eps": EPS}
    save("ch11_burnwire", res)
    return res


if __name__ == "__main__":
    r = main()
    print(r["part_a"])
    print("lumped", r["lumped"])
    for k, v in r["fd"].items():
        print(k, v["t_cut_s"], v["T_mid_end_C"], v["T_mid_ss_cond_only_C"])
    print(r["bus"])
