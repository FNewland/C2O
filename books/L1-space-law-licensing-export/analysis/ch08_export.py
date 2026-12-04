#!/usr/bin/env python3
"""L1 Chapter 8 — Export control: every computed number used in the classification.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch08_export.py
Writes ch08_export.json next to this file.

Sections
  C8.1  Imager against the aperture and spectral criteria (USML XV(a)(7), XV(e)(2),
        ECCN 9A515.a.1/.a.2/.g) with E-1 aperture 30 mm
  C8.2  Pointing and geolocation against USML XV(e)(10) (5 m CE90 from LEO) and the
        "0.02 deg per axis" wording of ITAR Supp. No. 1 to Part 126
  C8.3  Star tracker against USML XV(e)(16) (1 arcsec, 3 deg/s) and ECL 1-7.A.4.a (20 arcsec)
  C8.4  Iodine electric thruster against USML XV(e)(11)(iv) (300 mN and 1500 s, or 15 kW) and the
        Supp. No. 1 acceleration wording (0.1 g); C8.4m the earlier monopropellant against
        XV(e)(12) / 9A515.h (667.23 N) and the MT total-impulse trigger (8.41e5 N s)
  C8.5  Rad-hard thresholds (ECL 5504.2.g; 9A515.d/.e) stated for comparison
  C8.6  Export-event timeline for the launch campaign [ASSUMPTION dates, from T-0]
  C8.7  Problem 8.4 (0.40 m SWIR imager) numbers

Standard library + PyYAML.
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
G0 = 9.80665


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


mission = load("mission.yaml")
pay = load("subsystems/payload.yaml")
aocs = load("subsystems/aocs.yaml")
prop = load("subsystems/prop.yaml")
orbit = load("orbit.yaml")
h_m = float(orbit["altitude_km"]) * 1e3
out = {}

# ------------------------------------------------------------- C8.1 imager
D = 0.030                                     # E-1 [EXTENSION]
bands = mission["payload"]["bands"]
gsd = h_m * pay["pixel_pitch_um"] * 1e-6 / (pay["focal_length_mm"] * 1e-3)
out["C8.1"] = {
    "aperture_m": D, "n_bands": len(bands), "max_band_nm": max(bands), "min_band_nm": min(bands),
    "XV_a7_i_aperture_threshold_m": 0.50, "ratio_to_0.50": round(0.50 / D, 1),
    "9A515_a1_lower_m": 0.35, "ratio_to_0.35": round(0.35 / D, 1),
    "VNIR_upper_nm": 1000, "in_VNIR": max(bands) <= 1000 and min(bands) >= 400,
    "hyperspectral_threshold_bands": 40, "is_hyperspectral": len(bands) >= 40,
    "XV_e3_fpa_peak_threshold_nm": 900, "longest_band_below_900": max(bands) < 900,
    "gsd_nadir_m": round(gsd, 2),
    "XV_a7_ii_gsd_threshold_m_(hyperspectral only)": 30.0,
}

# ------------------------------------------------------------- C8.2 pointing / geolocation
modes = aocs["modes"] if "modes" in aocs else None
def find_modes(d):
    if isinstance(d, dict):
        if "NOMINAL" in d and isinstance(d["NOMINAL"], dict) and "pointing_sigma_deg" in d["NOMINAL"]:
            return d
        for v in d.values():
            r = find_modes(v)
            if r:
                return r
    return None
modes = find_modes(aocs)
st = aocs["sensors"]["star_tracker"]
CE90_K = math.sqrt(-2 * math.log(0.10))      # circular normal: CE90 = 2.146 sigma
def ground(sig_deg):
    return h_m * math.tan(math.radians(sig_deg))
pt = {}
for m in ("NOMINAL", "FINE_POINT"):
    s = modes[m]["pointing_sigma_deg"]
    pt[m] = {"sigma_deg": s, "ground_sigma_m": round(ground(s), 1), "CE90_m": round(CE90_K * ground(s), 1)}
know_cal = math.hypot(st["nea_cross_arcsec"], st["lf_bias_arcsec"])
know_uncal = math.sqrt(st["nea_cross_arcsec"] ** 2 + st["lf_bias_arcsec"] ** 2 + st["misalign_arcsec"] ** 2)
for lab, a in (("knowledge_calibrated", know_cal), ("knowledge_uncalibrated", know_uncal)):
    g = h_m * math.radians(a / 3600)
    pt[lab] = {"sigma_arcsec": round(a, 1), "ground_sigma_m": round(g, 1), "CE90_m": round(CE90_K * g, 1)}
out["C8.2"] = {"CE90_factor": round(CE90_K, 3), "modes": pt, "XV_e10_threshold_CE90_m": 5.0,
               "ratio_best_case_to_threshold": round(pt["knowledge_calibrated"]["CE90_m"] / 5.0, 1),
               "supp1_wording_deg": 0.02,
               "NOMINAL_better_than_0.02": modes["NOMINAL"]["pointing_sigma_deg"] < 0.02,
               "FINE_better_than_0.02": modes["FINE_POINT"]["pointing_sigma_deg"] < 0.02,
               "check_small_angle_nominal_m": round(h_m * math.radians(modes["NOMINAL"]["pointing_sigma_deg"]), 1)}

out["C8.2"]["sigma_g_for_5m_CE90_m"] = round(5.0 / CE90_K, 2)
out["C8.2"]["ratio_uncal_to_threshold"] = round(pt["knowledge_uncalibrated"]["CE90_m"] / 5.0, 1)
g1 = h_m * math.radians(1.0 / 3600)
out["C8.2"]["one_arcsec_tracker"] = {"ground_sigma_m": round(g1, 2), "CE90_m": round(CE90_K * g1, 2)}
out["C8.2"]["fpa_cooler_lift_K"] = pay["fpa_ambient_c"] - pay["fpa_cooler_target_c"]

# ------------------------------------------------------------- C8.3 star tracker
out["C8.3"] = {"nea_cross_arcsec": st["nea_cross_arcsec"], "nea_roll_arcsec": st["nea_roll_arcsec"],
               "XV_e16_threshold_arcsec": 1.0, "ECL_1_7_A_4_threshold_arcsec": 20.0,
               "cross_within_20": st["nea_cross_arcsec"] <= 20.0, "roll_within_20": st["nea_roll_arcsec"] <= 20.0}

# ------------------------------------------------------------- C8.4 thruster
# 2026-12-04: the baseline is an iodine gridded-ion thruster (L1-DR-21; S5 and prop.yaml).
# Electric propulsion is checked against USML XV(e)(11)(iv): thrust > 300 mN AND Isp > 1500 s,
# or input power > 15 kW. Both the EOSAT-1 operating point (prop.yaml) and the unit's published
# maxima (ThrustMe NPT30-I2-1U brochure, read 2026-12-04, via docs/compliance/
# EOSAT1_IODINE_BASELINE.md: 1.1 mN, 2400 s, 65 W) are compared. 9A515.h (mono/bipropellant
# thrusters) does not apply.
F = prop["thrust_n"]
isp = prop["isp_s"]
P_fire = prop["firing_power_w"]
UNIT_MAX = {"thrust_N": 1.1e-3, "isp_s": 2400.0, "power_W": 65.0}          # [DS]
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
acc = UNIT_MAX["thrust_N"] / m_wet
out["C8.4"] = {"propellant": prop.get("propellant"), "thrust_N": F, "isp_s": isp, "firing_power_W": P_fire,
               "unit_max": UNIT_MAX,
               "XV_e11_iv_thrust_N": 0.300, "XV_e11_iv_isp_s": 1500.0, "XV_e11_iv_power_W": 15000.0,
               "thrust_ratio_unit_max": round(0.300 / UNIT_MAX["thrust_N"], 0),
               "thrust_ratio_operating": round(0.300 / F, 0),
               "isp_above_1500_unit_max": UNIT_MAX["isp_s"] > 1500.0,
               "meets_thrust_and_isp": UNIT_MAX["thrust_N"] > 0.300 and UNIT_MAX["isp_s"] > 1500.0,
               "power_ratio_unit_max": round(15000.0 / UNIT_MAX["power_W"], 0),
               "meets_XV_e11_iv": (UNIT_MAX["thrust_N"] > 0.300 and UNIT_MAX["isp_s"] > 1500.0)
                                  or UNIT_MAX["power_W"] > 15000.0,
               "wet_mass_kg": round(m_wet, 3),
               "acceleration_m_s2_unit_max": float(f"{acc:.3e}"), "acceleration_g_unit_max": float(f"{acc / G0:.3e}"),
               "supp1_threshold_g": 0.1, "supp1_ratio": round(0.1 / (acc / G0), -2)}

# C8.4m: the earlier monopropellant baseline (frozen inputs of 2026-12-01, prop.yaml before L1-DR-21),
# kept for the worked case in section 8.7.1.
F_m, mp_m, dry_m, isp_bol_m, isp_eol_m = 0.33, 0.400, 12.0, 220.0, 196.0
isp_mean = (isp_bol_m + isp_eol_m) / 2
I_tot = mp_m * isp_mean * G0
acc_m = F_m / (dry_m + mp_m)
out["C8.4m"] = {"thrust_N": F_m, "threshold_N": 667.23, "ratio": round(667.23 / F_m, 0),
                "total_impulse_Ns": round(I_tot, 0), "MT_trigger_Ns": 8.41e5,
                "impulse_ratio": round(8.41e5 / I_tot, 0),
                "acceleration_m_s2": round(acc_m, 4), "acceleration_g": round(acc_m / G0, 5),
                "supp1_threshold_g": 0.1, "supp1_ratio": round(0.1 / (acc_m / G0), 0),
                "check_lbf": round(667.23 / 4.448222, 2)}

# ------------------------------------------------------------- C8.5 rad-hard
out["C8.5"] = {"ECL_5504_2_g_TID_rad_Si": 5e5, "ECL_5504_2_g_doserate_rad_s": 5e8, "ECL_neutron_n_cm2": 1e14,
               "ECL_SEU_err_bit_day": 1e-7, "EAR_9A515_e1_TID_band_rad": [1e5, 5e5], "EAR_9A515_e1_LET": 80,
               "Gy_per_rad": 0.01, "check_5e5_rad_in_Gy": 5e5 * 0.01}

# ------------------------------------------------------------- C8.6 timeline
t0 = dt.date(2026, 8, 20)
events = [  # (label, days before T-0)  [ASSUMPTION: typical rideshare milestones]
    ("Launch services agreement signed; ICD and safety data exchange begin", 365),
    ("Interface data package and mass/CoM data to broker and launch provider", 270),
    ("Fit-check of engineering model at dispenser supplier", 180),
    ("Flight unit shipped to the US integration site", 45),
    ("Integration into dispenser at the launch site", 30),
    ("Launch (T-0)", 0),
    ("Post-launch data exchange (state vectors, separation report)", -7),
]
out["C8.6"] = {"T0": t0.isoformat(), "events": [{"event": e, "days": d,
                                                 "date": (t0 - dt.timedelta(days=d)).isoformat()} for e, d in events]}

# ------------------------------------------------------------- C8.7 problem 8.4
D2 = 0.40
lam = 1.6e-6                                  # SWIR band centre for the problem [ASSUMPTION]
out["C8.7"] = {"aperture_m": D2, "in_9A515_a1_band": 0.35 < D2 <= 0.50, "above_XV_0.50": D2 > 0.50,
               "SWIR_triggers_9A515_a2": True,
               "diffraction_ground_m_1600nm": round(1.22 * lam / D2 * h_m, 1)}

(HERE / "ch08_export.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=1))
