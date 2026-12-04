#!/usr/bin/env python3
"""P1 Ch. 12 -- thermal interface of the EOSAT-1 focal plane.

Computes, from sim/configs/eosat1/subsystems/tcs.yaml and payload.yaml:

  T1  The simulator's cooler-authority law (tcs_basic._fpa_achievable_lift_k):
      achievable lift and floor at the reference sinks, and the sink at which
      the -15 C setpoint just holds (idle and imaging).  Checked by
      substituting the root back into the heat balance.
  T2  The COP the configuration implies (27 K lift, UA = C/tau), the Carnot
      COP, the fraction of Carnot, and Goldsmid's optimum-current COP of a
      single-stage Bi2Te3 module at the same lift (ZT = 0.73 as quoted in
      tcs_basic).  Limiting case: COP_TEC -> Carnot as ZT -> infinity.
  T3  A bottom-up estimate of the parasitic conductance of a physically
      isolated cold stage (radiation + supports + flex harness) and the
      cooler input it needs, against the 15 W allocation.  Second route:
      linearised radiation vs exact T^4 difference.
  T4  Temperatures down the chain bracket -> cold finger -> die and the
      readiness band, read from tcs.yaml fpa_envelope.
  T5  Dark signal at the die across the readiness band and uncooled, for a
      stated doubling temperature [ASSUMPTION], against read noise.

Writes ch12_thermal_interface.json.  Standard library + numpy + PyYAML.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
T0 = 273.15
SIGMA = 5.670374419e-8

tcs = yaml.safe_load(open(CFG / "subsystems/tcs.yaml", encoding="utf-8"))
pay = yaml.safe_load(open(CFG / "subsystems/payload.yaml", encoding="utf-8"))

zone = next(z for z in tcs["zones"] if z["name"] == "fpa")
C_FPA = float(zone["capacitance_j_per_c"])        # 100 J/K
TAU_FPA = float(zone["time_constant_s"])           # 120 s
UA = C_FPA / TAU_FPA                               # 0.833 W/K
P_COOL = float(tcs["fpa_cooler_power_w"])          # 15 W
ETA = float(tcs["fpa_cooler_carnot_fraction"])     # 0.23
Q_IMG = float(tcs["fpa_imaging_load_w"])           # 2.0 W
MAX_LIFT = float(tcs["fpa_cooler_max_lift_k"])     # 40 K
ENV = tcs["fpa_envelope"]
SETPOINT = float(ENV["setpoint_default_c"])        # -15 C
assert abs(float(pay["fpa_cooler_power_w"]) - P_COOL) < 1e-9


def lift(sink_c: float, q_load: float, ua: float = UA, eta: float = ETA, p: float = P_COOL) -> float:
    """Positive root of ua dT^2 + (q + eta p) dT - eta p Th = 0 (tcs_basic)."""
    th = sink_c + T0
    b = q_load + eta * p
    disc = b * b + 4.0 * ua * eta * p * th
    return min((math.sqrt(disc) - b) / (2.0 * ua), MAX_LIFT)


def residual(sink_c: float, q_load: float, dT: float, ua: float = UA) -> float:
    th = sink_c + T0
    tc = th - dT
    return ETA * P_COOL * tc / dT - (ua * dT + q_load)


def sink_for_setpoint(q_load: float, ua: float = UA) -> float:
    lo, hi = -40.0, 80.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid - lift(mid, q_load, ua) < SETPOINT:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


out: dict = {"inputs": {"C_fpa_J_per_K": C_FPA, "tau_s": TAU_FPA, "UA_W_per_K": UA,
                        "P_cooler_W": P_COOL, "carnot_fraction": ETA,
                        "imaging_load_W": Q_IMG, "setpoint_C": SETPOINT}}

# --- T1 ----------------------------------------------------------------------
cases = {"sink +12 idle": (12.0, 0.0), "sink +12 imaging": (12.0, Q_IMG),
         "sink +20 idle": (20.0, 0.0),
         # imager-node temperatures computed in S2 Ch. 8 (NUMBERS_ch08 I3-I5)
         "S2 nominal, cooler off (+10.9)": (10.9, Q_IMG),
         "S2 cooler running (+16.5)": (16.5, Q_IMG),
         "S2 hot imaging (+37.9)": (37.9, Q_IMG)}
t1 = {}
for k, (s, q) in cases.items():
    d = lift(s, q)
    t1[k] = {"sink_C": s, "load_W": q, "lift_K": round(d, 2), "floor_C": round(s - d, 2),
             "margin_to_setpoint_K": round(SETPOINT - (s - d), 2),
             "balance_residual_W": residual(s, q, d)}
t1["sink at which -15 C just holds, idle (C)"] = round(sink_for_setpoint(0.0), 2)
t1["sink at which -15 C just holds, imaging (C)"] = round(sink_for_setpoint(Q_IMG), 2)
t1["lift cost of the 2 W imaging load at +12 C sink (K)"] = round(lift(12, 0) - lift(12, Q_IMG), 2)
out["T1_simulator_law"] = t1

# --- T2 ----------------------------------------------------------------------
th, tc = 12.0 + T0, SETPOINT + T0
dT = th - tc
q_par = UA * dT
cop_req = q_par / P_COOL
cop_carnot = tc / dT
ZT = 0.73
g = math.sqrt(1.0 + ZT)
cop_tec = (tc / dT) * (g - th / tc) / (g + 1.0)
g_big = math.sqrt(1.0 + 1e6)
cop_tec_inf = (tc / dT) * (g_big - th / tc) / (g_big + 1.0)
out["T2_cop"] = {"lift_K": dT, "parasitic_heat_W": round(q_par, 2), "COP_required": round(cop_req, 3),
                 "COP_carnot": round(cop_carnot, 3), "fraction_of_carnot": round(cop_req / cop_carnot, 4),
                 "COP_TEC_optimum_ZT0.73": round(cop_tec, 3),
                 "check_COP_TEC_ZT_to_infinity_over_carnot": round(cop_tec_inf / cop_carnot, 4)}

# --- T3 bottom-up cold stage -------------------------------------------------
# [ASSUMPTION] geometry of a packaged four-line die on a copper cold finger
A_RAD = 2.4e-3        # m^2, exposed area of die package + cold finger
EPS_EFF = 0.05        # effective emittance pair, gold-plated finger, low-e shield
N_POST, D_POST, L_POST, K_G10 = 3, 3e-3, 10e-3, 0.29   # G10 support posts
N_TR, W_TR, T_TR, L_TR, K_CU = 40, 100e-6, 35e-6, 50e-3, 400.0   # flex traces
tm = 0.5 * (th + tc)
g_rad_lin = 4 * EPS_EFF * SIGMA * tm ** 3 * A_RAD
q_rad_exact = EPS_EFF * SIGMA * A_RAD * (th ** 4 - tc ** 4)
g_posts = N_POST * K_G10 * (math.pi * D_POST ** 2 / 4) / L_POST
g_flex = N_TR * K_CU * W_TR * T_TR / L_TR
g_bottom_up = g_rad_lin + g_posts + g_flex
G_DESIGN = 0.05       # [ASSUMPTION] adopted design value, x20 margin; same as S2 Ch. 8 C3
q_phys = G_DESIGN * dT + Q_IMG
p_stirling = q_phys / (ETA * cop_carnot)
p_tec = q_phys / cop_tec
DRIVER_EFF = 0.8      # [ASSUMPTION] cooler driver efficiency
lift_phys_15 = lift(12.0, Q_IMG, ua=G_DESIGN)
out["T3_physical_cold_stage"] = {
    "G_radiation_linearised_W_per_K": round(g_rad_lin, 5),
    "Q_radiation_exact_W": round(q_rad_exact, 4),
    "Q_radiation_linearised_W": round(g_rad_lin * dT, 4),
    "G_posts_W_per_K": round(g_posts, 5), "G_flex_W_per_K": round(g_flex, 5),
    "G_bottom_up_W_per_K": round(g_bottom_up, 5),
    "G_design_W_per_K": G_DESIGN, "design_over_bottom_up": round(G_DESIGN / g_bottom_up, 1),
    "heat_to_pump_imaging_W": round(q_phys, 2),
    "input_stirling_23pct_W": round(p_stirling, 2),
    "input_TEC_optimum_W": round(p_tec, 2),
    "input_TEC_with_driver_W": round(p_tec / DRIVER_EFF, 2),
    "allocation_over_TEC_need": round(P_COOL / (p_tec / DRIVER_EFF), 1),
    "UA_config_over_design": round(UA / G_DESIGN, 1),
    "floor_with_G_design_15W_sink12_imaging_C": round(12.0 - lift_phys_15, 1),
    "lift_capped_at_max": lift_phys_15 >= MAX_LIFT - 1e-9,
}

# --- T4 chain ----------------------------------------------------------------
finger = SETPOINT + float(ENV["detector_offset_c"])
die = finger + float(ENV["die_offset_c"])
ready_lo = SETPOINT - float(ENV["ready_band_below_k"])
ready_hi = min(SETPOINT + float(ENV["ready_band_above_k"]), float(ENV["imaging_max_c"]))
out["T4_chain"] = {"bracket_0x0408_C": SETPOINT, "cold_finger_0x0601_C": finger, "die_0x0617_C": die,
                   "ready_band_C": [ready_lo, ready_hi], "imaging_max_C": ENV["imaging_max_c"],
                   "control_3sigma_K": ENV["control_3sigma_k"], "uncooled_max_C": ENV["uncooled_max_c"]}

# --- T5 dark signal ----------------------------------------------------------
D_REF = 200.0          # e-/s at -15 C [X-04]
T_DOUBLE = 7.0         # K [ASSUMPTION], same as ch05_detector.py TD
READ = 25.0            # e- [X-04]
T_INT = 1.0 / float(pay["line_rate_hz"])
def dark(t_c: float) -> float:
    return D_REF * 2.0 ** ((t_c - SETPOINT) / T_DOUBLE)
t5 = {}
for lab, t in {"setpoint -15": -15.0, "readiness top -10": -10.0, "imaging max -3": -3.0,
               "uncooled +11.5": 11.5}.items():
    d = dark(t)
    s = d * T_INT
    t5[lab] = {"dark_e_per_s": round(d, 1), "dark_e_per_line": round(s, 2),
               "dark_shot_e": round(math.sqrt(s), 2),
               "dark_shot_over_read": round(math.sqrt(s) / READ, 3)}
t5["d(dark)/dT at -15 C (e-/s/K)"] = round(D_REF * math.log(2) / T_DOUBLE, 1)
t5["offset change per line for +5 K drift at -15 C (e-)"] = round((dark(-10.0) - dark(-15.0)) * T_INT, 2)
t5["offset change per line for +5 K drift at +11.5 C (e-)"] = round((dark(16.5) - dark(11.5)) * T_INT, 2)
t5["slope ratio +11.5 vs -15"] = round(2 ** (26.5 / T_DOUBLE), 1)
t5["t_int_s"] = T_INT
t5["doubling_K"] = T_DOUBLE
out["T5_dark"] = t5

with open(HERE / "ch12_thermal_interface.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
