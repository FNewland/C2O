#!/usr/bin/env python3
"""P2 Chapter 15 -- WE15.1: one day of EOSAT-1/AIS operations (receive over regions of
interest, decoded records played back on HIGH passes shared with the imager), its power,
storage, downlink and latency budgets; WE15.2: payload housekeeping limits; problem answers.

The planner of the simulator (smo_planner, GPL) is not imported; this script reimplements
the parts of its budget tracker the example needs (power, store, downlink per contact).

Inputs
  config  orbit.yaml TLE, five stations and 5 deg masks; ttc.yaml HIGH above 10 deg
  ch05    analysis/ch05_orbit_util.py (SGP4 + GMST, as Chapters 5-8); ch05_adc_sdr.json
          (payload user rates LOW 12.5 / HIGH 109.7 kbit/s)
  O1 log  nominal worst-beta margin 22.2 W; image 4 MB (payload.yaml image_size_mb)
  EXT     E1 3.5 W RECEIVE; E4 segment 7, 2500 MB; E5 48 B records; ch05 standby 0.94 W,
          SDR bottom-up 3.24 W
  [ASSUMPTION] receive region: sub-satellite point north of 45 N (the footprint then covers
          the Arctic, the North Atlantic and the North Pacific north of about 23 N); message rate while receiving equal to the
          10^6/day continuous rate of A4 (uniform per unit receive time); imager 20 images/day
          at 4 MB raw; HIGH playback priority: AIS records first, then images; STANDBY outside
          the regions; record latency = time from reception to the end of its playback (FIFO).
Run: python3 analysis/ch15_day_plan.py -> stdout + ch15_day_plan.json + ch15_day_plan.npz
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

import ch05_orbit_util as u

HERE = Path(__file__).resolve().parent
c05 = json.load(open(HERE / "ch05_adc_sdr.json"))
A = c05["A_contacts"]; G = c05["G_power"]
R: dict = {}

DT = 10.0
T_DAY = 86400.0
t = np.arange(0.0, T_DAY, DT)
r, _ = u.propagate(t)
lat, lon = u.subpoint(r)

LAT_ON = 45.0
in_roi = lat >= LAT_ON
R["lat_on_deg"] = LAT_ON
R["footprint_south_edge_deg"] = LAT_ON - 22.26          # Earth central angle to the horizon, H2
duty = float(in_roi.mean())
R["duty_receive"] = duty

# contacts
ttc = u.load_yaml("subsystems/ttc.yaml")
HIGH_MIN = next(x for x in ttc["tm_rate_tiers"] if x["name"] == "HIGH").get("min_elevation_deg", 10.0)
any5 = np.zeros_like(t, bool); any10 = np.zeros_like(t, bool)
for s in u.ORBIT["ground_stations"]:
    el = u.elevation_deg(r, u.site_ecef(s["lat_deg"], s["lon_deg"], s["alt_km"]),
                         u.up_vector(s["lat_deg"], s["lon_deg"]))
    any5 |= el >= s["min_elevation_deg"]
    any10 |= el >= HIGH_MIN
R["contact5_s"] = float(any5.sum() * DT); R["contact10_s"] = float(any10.sum() * DT)
R["HIGH_min_el_deg"] = float(HIGH_MIN)

# budgets
MSG_DAY = 1.0e6; REC_B = 48.0
rate_Bps = MSG_DAY * REC_B / T_DAY                    # while receiving
UR_HIGH = A["user_rate_high_bps"]; UR_LOW = A["user_rate_low_bps"]
N_IMG = 20; IMG_B = 4.0 * 2 ** 20
SEG_B = 2500e6
R["ais_mb_day"] = rate_Bps * in_roi.sum() * DT / 1e6
R["img_mb_day"] = N_IMG * IMG_B / 1e6
R["high_capacity_mb_day_this_day"] = R["contact10_s"] * UR_HIGH / 8 / 1e6
R["high_capacity_mb_day_ch05"] = A["capacity_high_refined_mb_day"]
R["share_ais_of_high"] = R["ais_mb_day"] / R["high_capacity_mb_day_this_day"]
R["share_total_of_high"] = (R["ais_mb_day"] + R["img_mb_day"]) / R["high_capacity_mb_day_this_day"]
R["cont_ais_mb_day"] = MSG_DAY * REC_B / 1e6
R["cont_share_total_of_high"] = (R["cont_ais_mb_day"] + R["img_mb_day"]) / R["high_capacity_mb_day_this_day"]
R["frac_roi_time_in_contact5"] = float((in_roi & any5).sum() / in_roi.sum())
R["frac_roi_time_in_contact10"] = float((in_roi & any10).sum() / in_roi.sum())

# FIFO simulation of AIS records (bytes) with HIGH playback, AIS first; images queued behind
queue = []          # list of [t_gen, bytes]
store = 0.0
img_backlog = 0.0
img_rate = N_IMG * IMG_B / T_DAY                      # images spread evenly (store accounting only)
fill = np.zeros_like(t); lat_samples = []; lat_w = []
dl_ais = 0.0; dl_img = 0.0
for k, tk in enumerate(t):
    if in_roi[k]:
        b = rate_Bps * DT
        queue.append([tk, b]); store += b
    img_backlog += img_rate * DT
    if any10[k]:
        cap = UR_HIGH / 8 * DT
        while cap > 0 and queue:
            tg, b = queue[0]
            take = min(b, cap)
            queue[0][1] -= take; cap -= take; store -= take; dl_ais += take
            if queue[0][1] <= 1e-9:
                lat_samples.append(tk + DT - tg); lat_w.append(1.0)
                queue.pop(0)
        if cap > 0:
            take = min(img_backlog, cap); img_backlog -= take; dl_img += take
    fill[k] = store
R["ais_downlinked_mb"] = dl_ais / 1e6
R["ais_left_end_mb"] = store / 1e6
R["img_downlinked_mb"] = dl_img / 1e6
R["img_backlog_end_mb"] = img_backlog / 1e6
R["check_ais_closure_mb"] = R["ais_mb_day"] - R["ais_downlinked_mb"] - R["ais_left_end_mb"]
R["store_peak_mb"] = float(fill.max() / 1e6)
R["store_peak_frac_segment"] = float(fill.max() / SEG_B)
L = np.array(lat_samples) / 60.0
R["latency_median_min"] = float(np.median(L)); R["latency_p95_min"] = float(np.percentile(L, 95))
R["latency_max_min"] = float(L.max())
# same with playback allowed on every contact at LOW when no HIGH is available (latency lever)
queue = []; L2 = []
for k, tk in enumerate(t):
    if in_roi[k]:
        queue.append([tk, rate_Bps * DT])
    if any5[k]:
        cap = (UR_HIGH if any10[k] else UR_LOW) / 8 * DT
        while cap > 0 and queue:
            take = min(queue[0][1], cap); queue[0][1] -= take; cap -= take
            if queue[0][1] <= 1e-9:
                L2.append((tk + DT - queue[0][0]) / 60.0); queue.pop(0)
L2 = np.array(L2)
R["latency_lowhigh_median_min"] = float(np.median(L2)); R["latency_lowhigh_p95_min"] = float(np.percentile(L2, 95))

# power
P_RX = 3.5; P_SB = G["standby_w"]; MARGIN = 22.2
R["P_avg_standby_outside_W"] = duty * P_RX + (1 - duty) * P_SB
R["P_avg_off_outside_W"] = duty * P_RX
R["margin_with_plan_W"] = MARGIN - R["P_avg_standby_outside_W"]
R["margin_continuous_W"] = MARGIN - P_RX
R["check_power_limits"] = [MARGIN - P_RX, MARGIN - P_SB]

np.savez_compressed(HERE / "ch15_day_plan.npz", t=t, in_roi=in_roi, any5=any5, any10=any10, fill=fill)

# ------------------------------------------------------------------ WE15.2 housekeeping limits
KB = 1.380649e-23
c04 = json.load(open(HERE / "ch04_front_end.json"))
TSYS = c04["lpf"]["tsys_with_lpf_k"]
floor = 10 * math.log10(KB * TSYS * 25e3) + 30
R["hk_noise_floor_nominal_dBm"] = floor
R["hk_noise_floor_yellow_hi_dBm"] = floor + 3.0
R["hk_noise_floor_red_hi_dBm"] = floor + 6.0
R["hk_noise_floor_yellow_lo_dBm"] = floor - 3.0
R["hk_Tant_at_yellow_K"] = (TSYS * 10 ** 0.3) - (TSYS - 290.0)
R["hk_Tant_at_red_K"] = (TSYS * 10 ** 0.6) - (TSYS - 290.0)
R["hk_cal_rise_enr5_dB"] = 10 * math.log10((TSYS + 290 * 10 ** 0.5) / TSYS)
I_NOM = 3.5 / 28.8
R["hk_line_current_nom_A"] = I_NOM
R["hk_line_current_bottomup_A"] = G["dc_input_w"] / 28.8
R["hk_overcurrent_150pct_A"] = 1.5 * I_NOM
R["hk_lna_current_nom_mA"] = 56.0
R["seg_days_at_rate"] = SEG_B / (R["ais_mb_day"] * 1e6)

# ------------------------------------------------------------------ problems
R["P1_duty_for_low_only"] = A["capacity_low_refined_mb_day"] / 48.0
R["P1_duty_check_ch05"] = c05["B_misc"]["decoded_duty_fitting_low"]
# P15.4 latency of a Beaufort Sea detection with HIGH-only playback (target in Canadian Arctic ROI)
beau = (lat >= 66) & (lat < 76) & (lon >= -150) & (lon < -120)
R["P4_beaufort_frac_time"] = float(beau.mean())
queue = []; L3 = []
for k, tk in enumerate(t):
    if in_roi[k]:
        queue.append([tk, rate_Bps * DT, bool(beau[k])])
    if any10[k]:
        cap = UR_HIGH / 8 * DT
        while cap > 0 and queue:
            take = min(queue[0][1], cap); queue[0][1] -= take; cap -= take
            if queue[0][1] <= 1e-9:
                if queue[0][2]:
                    L3.append((tk + DT - queue[0][0]) / 60.0)
                queue.pop(0)
L3 = np.array(L3)
R["P4_beaufort_latency_median_min"] = float(np.median(L3)) if len(L3) else float("nan")
R["P4_beaufort_latency_p95_min"] = float(np.percentile(L3, 95)) if len(L3) else float("nan")
# P15.6 energy per orbit with the plan
R["P6_energy_per_orbit_Wh"] = R["P_avg_standby_outside_W"] * (86400.0 / float(u.ORBIT["tle_line2"][52:63])) / 3600.0

# P15.7 antenna temperature for a floor 3.5 dB above baseline; P15.8 spare HIGH for images
R["P7_Tant_3p5dB_K"] = TSYS * 10 ** 0.35 - (TSYS - 290.0)
R["P8_spare_high_mb"] = R["high_capacity_mb_day_this_day"] - R["cont_ais_mb_day"] - R["img_mb_day"]
R["P8_extra_images"] = R["P8_spare_high_mb"] * 1e6 / IMG_B
R["P6_ratio_to_continuous"] = R["P6_energy_per_orbit_Wh"] / (3.5 * (86400.0 / float(u.ORBIT["tle_line2"][52:63])) / 3600.0)
R["step1_standby_current_A"] = P_SB / 28.8
R["step3_receive_current_A"] = G["dc_input_w"] / 28.8

out = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in R.items()}
(HERE / "ch15_day_plan.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in out.items():
    print(f"{k:42s} {v}")
