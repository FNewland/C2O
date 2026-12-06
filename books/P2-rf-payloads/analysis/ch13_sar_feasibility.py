#!/usr/bin/env python3
"""P2 Chapter 13 -- small-satellite SAR: can the EOSAT-1 bus fly an ICEYE-class radar?

WE13.1 energy, power delivery and battery behaviour of one SAR take on the EOSAT-1 bus;
WE13.2 raw data of a scene against the EOSAT-1 S-band HIGH rung and the X-band rate a
SAR mission needs; supporting numbers (antenna area against the 6U faces, thermal load of
the take, pulse buffer, multipactor voltages, NESZ-driven antenna area) and problem answers.

Inputs
  config  sim/configs/eosat1/subsystems/eps.yaml  battery 100 Wh, OCV 24.0-33.6 V linear,
          internal_r_ohm 0.05, charge_efficiency 0.94
  config  sim/configs/eosat1/simulation.yaml       bus_protection uv 28.4 V, eps_safe 27.7 V,
          aocs_safe 26.1 V, cascade 25.9 V
  config  sim/configs/eosat1/orbit.yaml           altitude, Earth radius, TLE mean motion
  O1 log  nominal worst-beta: gen 45.1 W, load 22.9 W, margin 22.2 W, min SoC 86.9 %;
          nominal_imaging load 26.5 W; image dump 262.1 s at HIGH
  ch12    analysis/ch12_sar.json (ICEYE-class radar at 513 km: PRF, tau, echo spread,
          A_min, NESZ chain)
  ch05    analysis/ch05_adc_sdr.json (HIGH user rate 109.7 kbit/s, 196.4 MB/day, union
          contact time above 10 deg and 5 deg)
  EOP-ICEYE 4 kW peak RF, 3.2 x 0.4 m, ~85 kg, 100 MHz
  [ASSUMPTION] PA efficiency 0.30; take 60 s at 15 % duty; receive chain + recorder
          50 W during a take; scene = 10 s of data; complex sampling 1.2 B at 8+8 bit;
          BAQ 8->4 bit (ratio 2); PA/antenna thermal mass 2 kg at 900 J/(kg K);
          pulse-buffer droop 10 %; 64 T/R modules for the multipactor comparison.
Run: python3 analysis/ch13_sar_feasibility.py  -> stdout + ch13_sar_feasibility.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))
orb = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
c12 = json.load(open(HERE / "ch12_sar.json"))["results"]
c05 = json.load(open(HERE / "ch05_adc_sdr.json"))["A_contacts"]

R: dict = {}
C = 299_792_458.0
# ------------------------------------------------------------------ inputs
bat = eps["battery"]
CAP_WH = float(bat["capacity_wh"]); V0 = float(bat["soc_0_v"]); V100 = float(bat["soc_100_v"])
RINT = float(bat["internal_r_ohm"]); ETA_CH = float(bat["charge_efficiency"])
bp = sim["eps"]["bus_protection"] if "eps" in sim else sim["bus_protection"]
UV, EPS_SAFE, AOCS_SAFE, CASCADE = (float(bp[k]) for k in ("uv_v", "eps_safe_v", "aocs_safe_v", "cascade_v"))
N_REV = float(orb["tle_line2"][52:63]); PERIOD_S = 86400.0 / N_REV
GEN, LOAD, MARGIN, SOC_MIN = 45.1, 22.9, 22.2, 0.869        # O1 log nominal worst-beta
LOAD_IMG = 26.5                                               # O1 log nominal_imaging
T_IMG_HIGH = 262.1                                            # O1 log image dump, s

P_RF_PEAK = 4000.0; DUTY = 0.15; ETA_PA = 0.30; T_TAKE = 60.0; P_OVH = 50.0
PRF = c12["PRF_selected_Hz"]; TAU = c12["tau_selected_us"] * 1e-6
ECHO = c12["echo_spread_30km_us"] * 1e-6
B_R = 100e6; FS = 1.2 * B_R; BITS_IQ = 16; BAQ = 2.0; T_SCENE = 10.0
M_TH, C_TH = 2.0, 900.0
FACE_MAX = 0.366 * 0.226                                      # largest 6U face, eps.yaml comment / geometry
R.update(period_s=PERIOD_S, uv_v=UV, eps_safe_v=EPS_SAFE, aocs_safe_v=AOCS_SAFE, cascade_v=CASCADE,
         r_int_ohm=RINT)

def ocv(soc):
    return V0 + (V100 - V0) * soc

def soc_at_v(v):
    return (v - V0) / (V100 - V0)

R["soc_at_uv"] = soc_at_v(UV)
R["soc_at_eps_safe"] = soc_at_v(EPS_SAFE)

# ------------------------------------------------------------------ WE13.1 energy
P_RF_AVG = P_RF_PEAK * DUTY
P_DC_PEAK = P_RF_PEAK / ETA_PA
P_DC_AVG = P_RF_AVG / ETA_PA
P_TAKE = P_DC_AVG + P_OVH
E_TAKE_WH = P_TAKE * T_TAKE / 3600.0
E_TAKE_PA_WH = P_DC_AVG * T_TAKE / 3600.0
R.update(P_rf_avg_W=P_RF_AVG, P_dc_peak_W=P_DC_PEAK, P_dc_avg_W=P_DC_AVG, P_take_W=P_TAKE,
         E_take_Wh=E_TAKE_WH, E_take_pa_only_Wh=E_TAKE_PA_WH)
R["E_take_zero_duty_Wh"] = P_OVH * T_TAKE / 3600.0           # limiting case
R["E_take_frac_capacity"] = E_TAKE_WH / CAP_WH
E_IMG_ORBIT = (LOAD_IMG - LOAD) * PERIOD_S / 3600.0
R["E_imaging_increment_per_orbit_Wh"] = E_IMG_ORBIT
R["ratio_take_to_imaging_orbit"] = E_TAKE_WH / E_IMG_ORBIT
R["E_surplus_per_orbit_Wh"] = MARGIN * PERIOD_S / 3600.0
R["recharge_orbits"] = E_TAKE_WH / (ETA_CH * MARGIN) / (PERIOD_S / 3600.0)
R["takes_per_day_energy"] = N_REV * ETA_CH * R["E_surplus_per_orbit_Wh"] / E_TAKE_WH
R["soc_after_take_energy_only"] = SOC_MIN - E_TAKE_WH / CAP_WH
R["usable_to_uv_Wh"] = (SOC_MIN - R["soc_at_uv"]) * CAP_WH

# power delivery through the internal resistance
def current_for_power(p, voc):
    disc = voc ** 2 - 4 * RINT * p
    if disc < 0:
        return float("nan")
    return (voc - math.sqrt(disc)) / (2 * RINT)

voc0 = ocv(SOC_MIN)
R["ocv_start_V"] = voc0
R["P_max_transfer_start_W"] = voc0 ** 2 / (4 * RINT)
R["P_max_transfer_at_uv_soc_W"] = ocv(R["soc_at_uv"]) ** 2 / (4 * RINT)
I0 = current_for_power(P_TAKE + LOAD, voc0)
R["I_start_A"] = I0
R["V_bus_start_V"] = voc0 - I0 * RINT
R["C_rate_start"] = I0 / (CAP_WH / 28.8)
R["I_peak_if_direct_A"] = P_DC_PEAK / 28.8
R["peak_exceeds_max_transfer"] = P_DC_PEAK > R["P_max_transfer_start_W"]
# highest constant take load the battery can carry for T_TAKE with the bus above uv throughout
def bus_end(p, t=T_TAKE):
    soc = SOC_MIN; dt = 0.1
    vmin = 1e9
    for _ in range(int(t / dt)):
        voc = ocv(soc); i = current_for_power(p + LOAD, voc)
        if math.isnan(i):
            return -1.0
        v = voc - i * RINT; vmin = min(vmin, v)
        soc -= voc * i * dt / 3600.0 / CAP_WH   # cell energy: load plus I^2 R
    return vmin
lo, hi = 0.0, 3000.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if bus_end(mid) >= UV:
        lo = mid
    else:
        hi = mid
R["P_take_max_for_uv_W"] = lo
R["duty_max_for_uv"] = (lo - P_OVH) * ETA_PA / P_RF_PEAK

# time series of a take (Fig 13.2): 10 min before, take, recharge over two orbits
dt = 0.5
t = np.arange(-600.0, 2 * PERIOD_S, dt)
soc = np.empty_like(t); vbus = np.empty_like(t); pload = np.empty_like(t)
s = SOC_MIN
loss_j = 0.0
t_cross = {}
for k, tk in enumerate(t):
    on = 0.0 <= tk < T_TAKE
    p = LOAD + (P_TAKE if on else 0.0)
    voc = ocv(s)
    if on:
        i = current_for_power(p, voc)
        v = voc - i * RINT
        s -= voc * i * dt / 3600.0 / CAP_WH
        loss_j = loss_j + i * i * RINT * dt
        for name, lev in (("uv", UV), ("eps_safe", EPS_SAFE), ("aocs_safe", AOCS_SAFE), ("cascade", CASCADE)):
            if v < lev and name not in t_cross:
                t_cross[name] = float(tk)
    else:
        # orbit-average surplus charges the battery (eclipse structure ignored), capped at 100 %
        v = voc
        if tk >= T_TAKE:
            s = min(1.0, s + ETA_CH * MARGIN * dt / 3600.0 / CAP_WH) if s < SOC_MIN else s
    soc[k] = s; vbus[k] = v; pload[k] = p
R["t_cross_s"] = t_cross
R["soc_end_take"] = float(soc[np.searchsorted(t, T_TAKE) - 1])
R["V_bus_end_take_V"] = float(vbus[np.searchsorted(t, T_TAKE) - 1])
R["V_bus_min_take_V"] = float(vbus[(t >= 0) & (t < T_TAKE)].min())
rec = t[(t >= T_TAKE) & (soc >= SOC_MIN - 1e-6)]
R["recharge_time_numeric_s"] = float(rec[0] - T_TAKE) if len(rec) else float("nan")
R["recharge_orbits_numeric"] = R["recharge_time_numeric_s"] / PERIOD_S
np.savez_compressed(HERE / "ch13_take_timeline.npz", t=t, soc=soc, vbus=vbus, pload=pload)
# check: energy drawn from cells during the take vs P*t + I^2 R t
R["check_energy_drawn_Wh"] = (SOC_MIN - R["soc_end_take"]) * CAP_WH
R["check_energy_loads_Wh"] = (P_TAKE + LOAD) * T_TAKE / 3600.0
R["check_I2R_loss_Wh"] = loss_j / 3600.0
R["check_energy_balance_Wh"] = R["check_energy_drawn_Wh"] - R["check_energy_loads_Wh"] - R["check_I2R_loss_Wh"]

# pulse buffer: peak drawn from a capacitor bank recharged between pulses
E_PULSE = P_DC_PEAK * TAU
V1 = 28.8; V2 = 0.9 * V1
R["E_pulse_J"] = E_PULSE
R["C_buffer_F"] = 2 * E_PULSE / (V1 ** 2 - V2 ** 2)
R["pulses_per_take"] = PRF * T_TAKE

# thermal
Q_TAKE = (P_DC_AVG - P_RF_AVG) * T_TAKE
R["Q_take_J"] = Q_TAKE
R["dT_thermal_mass_K"] = Q_TAKE / (M_TH * C_TH)
R["Q_orbit_avg_W"] = Q_TAKE / PERIOD_S
R["P_heat_during_take_W"] = P_DC_AVG - P_RF_AVG + P_OVH

# ------------------------------------------------------------------ antenna
R["A_ant_m2"] = c12["A_ant_m2"]; R["A_min_m2"] = c12["A_min_m2"]
R["face_max_m2"] = FACE_MAX
R["faces_needed"] = c12["A_ant_m2"] / FACE_MAX
R["Amin_over_face"] = c12["A_min_m2"] / FACE_MAX
# incidence at which A_min falls to the largest face, X-band at 513 km
RE = float(orb["earth_radius_km"]) * 1e3; H = float(orb["altitude_km"]) * 1e3
LAM = c12["lambda_m"]; VS = c12["v_s_ms"]
def slant(ti_deg):
    ti = math.radians(ti_deg); tl = math.asin(RE * math.sin(ti) / (RE + H)); g = ti - tl
    return math.sqrt(RE ** 2 + (RE + H) ** 2 - 2 * RE * (RE + H) * math.cos(g))
def amin(ti_deg, lam=LAM):
    return 4 * VS * lam * slant(ti_deg) * math.tan(math.radians(ti_deg)) / C
lo, hi = 0.1, 30.0
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if amin(mid) > FACE_MAX:
        hi = mid
    else:
        lo = mid
R["inc_where_Amin_eq_face_deg"] = lo
R["check_Amin_30_recomputed_m2"] = amin(30.0)
R["freq_for_Amin_face_at30_GHz"] = 9.65 * c12["A_min_m2"] / FACE_MAX

# ------------------------------------------------------------------ WE13.2 data
win = ECHO + TAU
R["rx_window_us"] = win * 1e6
R["rx_window_fraction"] = win * PRF
R["rate_in_window_Gbps"] = FS * BITS_IQ / 1e9
R["rate_avg_raw_Gbps"] = FS * BITS_IQ * win * PRF / 1e9
R["rate_avg_baq_Gbps"] = R["rate_avg_raw_Gbps"] / BAQ
R["scene_raw_Gbit"] = R["rate_avg_raw_Gbps"] * T_SCENE
R["scene_baq_Gbit"] = R["scene_raw_Gbit"] / BAQ
R["scene_baq_GB"] = R["scene_baq_Gbit"] * 1e9 / 8 / 1e9
R["scene_baq_MB"] = R["scene_baq_Gbit"] * 1e9 / 8 / 1e6
R["scene_length_km"] = c12["v_g_ms"] * T_SCENE / 1e3
R["take_baq_GB"] = R["scene_baq_GB"] * T_TAKE / T_SCENE
R["take_frac_store"] = R["take_baq_GB"] * 1000 / 20000.0
UR_HIGH = c05["user_rate_high_bps"]
R["scene_dl_s_HIGH_channel"] = R["scene_baq_Gbit"] * 1e9 / 128000.0
R["scene_dl_s_HIGH_user"] = R["scene_baq_Gbit"] * 1e9 / UR_HIGH
R["scene_dl_days_HIGH_capacity"] = R["scene_baq_MB"] / c05["capacity_high_refined_mb_day"]
R["scene_over_image_dump"] = R["scene_dl_s_HIGH_channel"] / T_IMG_HIGH
R["check_image_dump_s"] = 4.0 * 2 ** 20 * 8 / 128000.0
T10 = c05["union_contact_10deg_s_day"]; T5 = c05["union_contact_5deg_s_day"]
R["xband_rate_20scenes_10deg_Mbps"] = 20 * R["scene_baq_Gbit"] * 1e3 / T10
R["xband_rate_20scenes_5deg_Mbps"] = 20 * R["scene_baq_Gbit"] * 1e3 / T5
R["ch12_P5_avg_rate_Mbps"] = c12["P5_avg_rate_Mbps"]

# ------------------------------------------------------------------ multipactor voltages
R["V_peak_single_line_V"] = math.sqrt(2 * P_RF_PEAK * 50.0)
R["V_peak_per_module_64_V"] = math.sqrt(2 * P_RF_PEAK / 64 * 50.0)
R["f_gap_product_1mm_GHzmm"] = 9.65 * 1.0

# ------------------------------------------------------------------ problems
# P13.1 minimum battery energy so that one take stays inside the 60 % DoD yellow limit
R["P1_min_capacity_dod60_Wh"] = E_TAKE_WH / 0.60
R["P1_min_capacity_uv_Wh"] = E_TAKE_WH / (1 - R["soc_at_uv"])
# P13.2 antenna area (8:1 aspect) for NESZ -20 dB at 500 km, 30 deg, other parameters as ch12
KB = 1.380649e-23; F = 10 ** 0.4; LS = 10 ** 0.3; ETA_A = 0.7; T0 = 290.0
H500 = 500e3
def nesz(area, h=H, ti=30.0, p_avg=P_RF_AVG, b=B_R):
    ti_r = math.radians(ti); tl = math.asin(RE * math.sin(ti_r) / (RE + h)); g = ti_r - tl
    r = math.sqrt(RE ** 2 + (RE + h) ** 2 - 2 * RE * (RE + h) * math.cos(g))
    vs = math.sqrt(398600.4418e9 / (RE + h))
    G = 4 * math.pi * ETA_A * area / LAM ** 2
    return (4 * (4 * math.pi) ** 3 * r ** 3 * KB * T0 * F * LS * b * vs * math.sin(ti_r)
            / (p_avg * G ** 2 * LAM ** 3 * C))
R["check_nesz_ch12_dB"] = 10 * math.log10(nesz(c12["A_ant_m2"]))
R["P2_nesz_500km_1p28_dB"] = 10 * math.log10(nesz(1.28, h=H500))
target = 10 ** (-20 / 10)
R["P2_area_for_m20dB_500km_m2"] = 1.28 * math.sqrt(nesz(1.28, h=H500) / target)
a = R["P2_area_for_m20dB_500km_m2"]
R["P2_dims_8to1_m"] = [math.sqrt(8 * a), math.sqrt(a / 8)]
# P13.3 X-band for 20 scenes/day (WE13.2 values) -- same as above
# P13.6 longest take at 15 % duty with the bus above uv
lo, hi = 0.0, 600.0
for _ in range(50):
    mid = 0.5 * (lo + hi)
    if bus_end(P_TAKE, t=mid) >= UV:
        lo = mid
    else:
        hi = mid
R["P6_longest_take_above_uv_s"] = lo
# P13.7 battery internal resistance needed to keep the bus above uv for the full take
def bus_end_r(r):
    global RINT
    old = RINT; RINT = r
    v = bus_end(P_TAKE)
    RINT = old
    return v
lo, hi = 0.0001, 0.05
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if bus_end_r(mid) >= UV:
        lo = mid
    else:
        hi = mid
R["P7_r_int_max_ohm"] = lo
# what a bus-compatible take gives up: duty limited by the bus (60 s above uv)
R["nesz_at_bus_duty_dB"] = c12["NESZ_dB"] + 10 * math.log10(DUTY / R["duty_max_for_uv"])
R["nesz_penalty_bus_duty_dB"] = 10 * math.log10(DUTY / R["duty_max_for_uv"])
# 4.9 s take covers this much ground
R["ground_km_in_longest_take"] = c12["v_g_ms"] * R["P6_longest_take_above_uv_s"] / 1e3
# supporting numbers quoted in the text
R["range_cubed_gain_700_500_dB"] = 30 * math.log10(700.0 / 500.0)
R["surface_err_phase_rad_1mm"] = 2 * math.pi * 1e-3 / LAM
R["surface_err_gain_loss_dB"] = -10 * math.log10(math.exp(-R["surface_err_phase_rad_1mm"] ** 2))
R["pri_us"] = 1e6 / PRF
R["drop_at_start_V"] = R["ocv_start_V"] - R["V_bus_start_V"]
R["s1_area_over_min"] = c12["S1_A_ant_m2"] / c12["S1_A_min_m2"]
R["mass_ratio_iceye_eosat"] = 85.0 / 12.378   # EOSAT-1 wet, iodine baseline (was 12.40)
R["P8_P_dc_avg_W"] = P_RF_AVG / 0.45 + P_OVH
R["P8_P_dc_peak_W"] = P_RF_PEAK / 0.45
# P13.8 PA efficiency 0.45
R["P8_E_take_eta45_Wh"] = (P_RF_AVG / 0.45 + P_OVH) * T_TAKE / 3600.0

def fmt(x):
    return round(x, 6) if isinstance(x, float) else x
out = {k: (fmt(v) if not isinstance(v, dict) else {kk: fmt(vv) for kk, vv in v.items()}) for k, v in R.items()}
(HERE / "ch13_sar_feasibility.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in out.items():
    print(f"{k:40s} {v}")
