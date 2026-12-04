#!/usr/bin/env python3
"""P2 Chapter 2 -- footprint geometry, emitter-to-satellite link budget,
sensitivity and dynamic range for EOSAT-1/AIS (WE2.2, WE2.3, Sections 2.3, 2.6,
problems 2.1, 2.3, 2.6, 2.7).

Same model as analysis/00_baseline_check.py (H1, H2), extended to every
elevation angle and to the sensitivity conversions of Section 2.3.

Run:  python3 analysis/ch02_link_budget.py [--json]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
C = 299_792_458.0
K_DB = -228.6            # dBW/K/Hz
K_B = 1.380649e-23       # J/K

orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
H = float(orbit["altitude_km"])
RE = float(orbit["earth_radius_km"])

F_AIS = 161.975e6
P_SHIP_A_DBM = 10 * math.log10(12.5e3)   # Class A, 12.5 W  [ASSUMPTION A1]
P_SHIP_B_DBM = 10 * math.log10(2.0e3)    # Class B, 2 W (problem 2.1)
FEEDER, G_SHIP, L_POL = 3.0, 0.0, 3.0    # [ASSUMPTION A1, A2]
G_SC = 0.0                               # E2
NF_LNA, T_ANT, B = 0.75, 290.0, 25e3     # E3
REQ_CN = 10.0                            # [ASSUMPTION A3]


def fspl_db(f, d_m):
    return 20 * math.log10(4 * math.pi * d_m * f / C)


def geometry(elev_deg, h=H, re=RE):
    """Return slant range (km), nadir angle (deg), Earth central angle (deg)."""
    e = math.radians(elev_deg)
    d = math.sqrt((re + h) ** 2 - (re * math.cos(e)) ** 2) - re * math.sin(e)
    eta = math.asin(re * math.cos(e) / (re + h))
    lam = math.pi / 2 - e - eta
    return d, math.degrees(eta), math.degrees(lam)


R = {"inputs": {"h_km": H, "re_km": RE}}

# ---- WE2.2 footprint
lam_max = math.acos(RE / (RE + H))
R["footprint"] = {
    "central_angle_deg": math.degrees(lam_max),
    "nadir_angle_horizon_deg": math.degrees(math.asin(RE / (RE + H))),
    "ground_radius_km": RE * lam_max,
    "area_km2": 2 * math.pi * RE ** 2 * (1 - math.cos(lam_max)),
    "earth_fraction": (1 - math.cos(lam_max)) / 2,
    "slant_range_horizon_km": geometry(0.0)[0],
    # check: slant range at horizon by Pythagoras (tangent line)
    "check_pythagoras_horizon_km": math.sqrt((RE + H) ** 2 - RE ** 2),
}
for el in (5.0, 10.0):
    d, eta, lam = geometry(el)
    R["footprint"][f"ground_radius_{int(el)}deg_km"] = RE * math.radians(lam)
    R["footprint"][f"area_{int(el)}deg_km2"] = 2 * math.pi * RE ** 2 * (1 - math.cos(math.radians(lam)))
    R["footprint"][f"slant_{int(el)}deg_km"] = d

# ---- noise
T_LNA = 290 * (10 ** (NF_LNA / 10) - 1)
T_SYS = T_ANT + T_LNA
N_DBM = K_DB + 10 * math.log10(T_SYS) + 10 * math.log10(B) + 30
R["noise"] = {
    "t_lna_k": T_LNA, "t_sys_k": T_SYS, "n_dbm": N_DBM,
    "n0_dbm_hz": N_DBM - 10 * math.log10(B),
    "check_ktb_linear_dbm": 10 * math.log10(K_B * T_SYS * B / 1e-3),
    "kt0_dbm_hz": 10 * math.log10(K_B * 290 / 1e-3),
    "min_detectable_dbm": N_DBM + REQ_CN,
}

# ---- WE2.3 budget table at chosen elevations
eirp_a = P_SHIP_A_DBM - FEEDER + G_SHIP
rows = []
for el in (90.0, 60.0, 30.0, 10.0, 5.0, 0.0):
    d, eta, lam = geometry(el)
    L = fspl_db(F_AIS, d * 1e3)
    pr = eirp_a - L_POL - L + G_SC
    rows.append({"elev_deg": el, "slant_km": d, "nadir_deg": eta, "central_deg": lam,
                 "fspl_db": L, "pr_dbm": pr, "cn_db": pr - N_DBM,
                 "margin_db": pr - N_DBM - REQ_CN})
R["budget_rows"] = rows
R["budget_line_items"] = {
    "p_ship_dbm": P_SHIP_A_DBM, "feeder_db": FEEDER, "g_ship_dbi": G_SHIP,
    "eirp_dbm": eirp_a, "l_pol_db": L_POL, "g_sc_dbi": G_SC,
}
R["nadir_minus_horizon_db"] = rows[0]["pr_dbm"] - rows[-1]["pr_dbm"]
R["check_20log_ratio_db"] = 20 * math.log10(rows[-1]["slant_km"] / rows[0]["slant_km"])
# frequency independence (problem 2.7): same difference at 1090 MHz
R["check_nadir_minus_horizon_1090_db"] = fspl_db(1090e6, rows[-1]["slant_km"] * 1e3) - fspl_db(1090e6, rows[0]["slant_km"] * 1e3)

# elevation at which the 10 dB C/N requirement is just met (beyond horizon -> report horizon margin)
# and the elevation at which received power is 6 dB below nadir
els = np.linspace(0, 90, 90001)
prs = np.array([eirp_a - L_POL - fspl_db(F_AIS, geometry(e)[0] * 1e3) for e in els])
R["elev_6db_below_nadir_deg"] = float(els[np.argmin(np.abs(prs - (prs[-1] - 6.0)))])
R["elev_10db_below_nadir_deg"] = float(els[np.argmin(np.abs(prs - (prs[-1] - 10.0)))])
# fraction of the footprint AREA (not angle) beyond the 30 deg elevation ring
lam30 = math.radians(geometry(30.0)[2])
R["area_fraction_inside_30deg"] = (1 - math.cos(lam30)) / (1 - math.cos(lam_max))
lam10 = math.radians(geometry(10.0)[2])
R["area_fraction_below_10deg"] = 1 - (1 - math.cos(lam10)) / (1 - math.cos(lam_max))

# ---- problem 2.1 Class B
eirp_b = P_SHIP_B_DBM - FEEDER + G_SHIP
pr_b_hor = eirp_b - L_POL - rows[-1]["fspl_db"] + G_SC
R["classB"] = {"p_dbm": P_SHIP_B_DBM, "pr_horizon_dbm": pr_b_hor,
               "pr_nadir_dbm": eirp_b - L_POL - rows[0]["fspl_db"],
               "cn_horizon_db": pr_b_hor - N_DBM, "margin_horizon_db": pr_b_hor - N_DBM - REQ_CN,
               "delta_vs_classA_db": P_SHIP_A_DBM - P_SHIP_B_DBM}

# ---- problem 2.3 / Section 2.6: dynamic range
strongest = rows[0]["pr_dbm"]                       # Class A at nadir
weakest = pr_b_hor                                  # Class B at horizon
R["dynamic"] = {
    "strongest_dbm": strongest, "weakest_dbm": weakest,
    "spread_db": strongest - weakest,
    # range from noise floor to strongest signal (what the ADC must hold)
    "strongest_over_noise_db": strongest - N_DBM,
    # with a +6 dB allowance for antenna-pattern peaks (half-wave dipole 2.15 dBi
    # on both ends vs 0 dBi in the budget) [ASSUMPTION]
    "with_pattern_allowance_db": strongest + 2 * 2.15 - N_DBM,
}

# ---- problem 2.6: published sensitivity conversion
S_DBM, BW = -112.0, 25e3
cn0 = S_DBM - (K_DB + 30)   # C/N0 for a signal at sensitivity relative to kT? no: need T. Convert:
# assume sensitivity is defined at C/N = 10 dB -> N = -122 dBm -> T_equiv
n_eq = S_DBM - REQ_CN
t_eq = 10 ** ((n_eq - 30 - K_DB - 10 * math.log10(BW)) / 10)
R["p26"] = {"sensitivity_dbm": S_DBM, "n_equiv_dbm": n_eq, "t_equiv_k": t_eq,
            "cn0_at_sensitivity_dbhz": S_DBM - (n_eq - 10 * math.log10(BW)),
            "nf_equiv_db_if_tant_290": 10 * math.log10(t_eq / 290)}
# Eb/N0 at the horizon for 9600 bit/s, from C/N0
cn0_h = rows[-1]["pr_dbm"] - R["noise"]["n0_dbm_hz"]
R["horizon_cn0_dbhz"] = cn0_h
R["horizon_ebn0_db"] = cn0_h - 10 * math.log10(9600)
R["check_ebn0_from_cn_db"] = rows[-1]["cn_db"] + 10 * math.log10(B / 9600)

# ---- antenna temperature sensitivity [ASSUMPTION cases]
R["tant_cases"] = {}
for ta in (290.0, 1000.0, 3000.0):
    ts = ta + T_LNA
    n = K_DB + 10 * math.log10(ts) + 10 * math.log10(B) + 30
    R["tant_cases"][f"{int(ta)}K"] = {"t_sys_k": ts, "n_dbm": n,
                                       "cn_horizon_db": rows[-1]["pr_dbm"] - n,
                                       "margin_horizon_db": rows[-1]["pr_dbm"] - n - REQ_CN}
# antenna temperature at which the horizon margin falls to zero
n_zero = rows[-1]["pr_dbm"] - REQ_CN
ts_zero = 10 ** ((n_zero - 30 - K_DB - 10 * math.log10(B)) / 10)
R["tant_for_zero_margin_k"] = ts_zero - T_LNA

# ---- ITU-M2084 benchmark of the geometry chain (as H1)
d950 = geometry(0.0, h=950.0)[0]
R["m2084_check"] = {"slant_950_km": d950,
                    "pr_model_dbm": eirp_a - L_POL - fspl_db(F_AIS, d950 * 1e3) + 1.6,
                    "published_dbm": -111.7}

# LNA share of system noise at T_ant = 1000 K
R["lna_share_at_1000K"] = T_LNA / (1000.0 + T_LNA)
# nadir angle at the inner edge of the outer 1500 km of ground range
gr_in = RE * lam_max - 1500.0
lam_in = gr_in / RE
d_in = math.sqrt((RE + H) ** 2 + RE ** 2 - 2 * (RE + H) * RE * math.cos(lam_in))
eta_in = math.degrees(math.asin(RE * math.sin(lam_in) / d_in))
R["outer1500_eta_inner_deg"] = eta_in
R["outer1500_eta_span_deg"] = math.degrees(math.asin(RE / (RE + H))) - eta_in
# SGP4 mean altitude 505.8 km (series baseline) vs 513 km: horizon path loss difference
d505 = math.sqrt((RE + 505.8) ** 2 - RE ** 2)
R["horizon_fspl_diff_505_vs_513_db"] = 20 * math.log10(geometry(0.0)[0] / d505)

# arrays for figures
R["_curve"] = {
    "elev": list(np.linspace(0, 90, 181)),
}

if __name__ == "__main__":
    if "--json" in sys.argv:
        out = {k: v for k, v in R.items() if not k.startswith("_")}
        print(json.dumps(out, indent=2))
    else:
        for k, v in R.items():
            if k.startswith("_"):
                continue
            if isinstance(v, dict):
                print(f"== {k}")
                for kk, vv in v.items():
                    print(f"   {kk:32s} {vv}" if not isinstance(vv, float) else f"   {kk:32s} {vv:.4f}")
            elif isinstance(v, list):
                print(f"== {k}")
                for r in v:
                    print("   " + "  ".join(f"{kk}={vv:.2f}" for kk, vv in r.items()))
            else:
                print(f"{k:36s} {v:.4f}")
