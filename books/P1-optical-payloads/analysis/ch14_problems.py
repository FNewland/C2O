#!/usr/bin/env python3
"""P1 Ch. 14 -- numerical answers to the end-of-chapter problems. Writes ch14_problems.json."""
from __future__ import annotations
import json, math
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
tcs = yaml.safe_load(open(REPO / "sim/configs/eosat1/subsystems/tcs.yaml", encoding="utf-8"))
geo = json.load(open(HERE / "ch14_geolocation.json"))
snr = json.load(open(HERE / "ch14_onorbit_snr.json"))
con = json.load(open(HERE / "ch14_constraints.json"))
env = tcs["fpa_envelope"]
ans = {}
# P14.1 first-light location tolerance: RSS of capture gate (3 sigma -> taken at face value) and 0.10 deg misalignment
gate, mis = geo["G1"]["capture gate 0.05 deg (3 sigma)"]["m_exact"], geo["G1"]["launch misalignment 0.10 deg [ASSUMPTION]"]["m_exact"]
ans["P14.1"] = {"gate_m": gate, "misalignment_m": mis, "sum_m": round(gate + mis, 1), "sum_px": round((gate + mis) / geo["GSD_m"], 0)}
# P14.2 bias of window-std estimator at 560 nm
ans["P14.2"] = {"E1_bias_pct_560": snr["560"]["E1_bias_pct"], "E2_bias_pct_560": snr["560"]["E2_bias_pct"],
                "agg_ratio_560": snr["560"]["agg_ratio"]}
# P14.4 FDIR thresholds at the default setpoint
sp = env["setpoint_default_c"]
ans["P14.4"] = {"ready_band_C": [sp - env["ready_band_below_k"], sp + env["ready_band_above_k"]],
                "imaging_max_C": env["imaging_max_c"], "hysteresis_s": 60,
                "loss_of_control_below_C": -22.5}
# P14.5 lunar trend
ans["P14.5"] = {"slope_sigma_1yr": con["C3"]["12 views over 1 yr"]["slope_sigma_pct_per_yr"],
                "months_monthly": con["C3"]["months_monthly_for_0.5pct_2sigma"]}
# P14.6 geolocation with N = 5 calibration images
items = [62.7, 10.0, 7.0, 8.3, geo["G2"]["N5"]["bias_sigma_m"]]
r = math.sqrt(sum(v * v for v in items))
ans["P14.6"] = {"bias_m": geo["G2"]["N5"]["bias_sigma_m"], "rss_m": round(r, 1), "rss_gsd": round(r / geo["GSD_m"], 2)}
# P14.7 activities per orbit within the 30 min thermal limit
act_s = con["C1"]["activity_booked_s"]
ans["P14.7"] = {"activities_in_30min": int(30 * 60 // act_s), "minutes_used": round(int(30 * 60 // act_s) * act_s / 60, 1)}
# P14.8 cooler energy per day for 10 activities
ans["P14.8"] = {"Wh_15W": round(10 * con["C1"]["cooler_energy_per_activity_Wh_15W"], 1),
                "Wh_4.81W": round(10 * con["C1"]["cooler_energy_per_activity_Wh_4.81W"], 1)}
json.dump(ans, open(HERE / "ch14_problems.json", "w"), indent=2)
print(json.dumps(ans, indent=2))
