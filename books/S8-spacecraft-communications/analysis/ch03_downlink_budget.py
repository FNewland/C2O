#!/usr/bin/env python3
"""S8 Chapter 3: EOSAT-1 S-band downlink and UHF beacon budgets from the spacecraft side.

Also the core budget functions imported by the other ch03_* scripts.

Prints:
  * EIRP chain (E4 breakdown of the 2.0 dB implementation loss) and the two
    bookkeepings (config: EIRP 6.0 dBW with 2.0 dB in the loss column; physical:
    radiated EIRP with feed losses taken before the antenna);
  * the full design-control table for HIGH at Troll, 5 deg;
  * margins per rung and station at 5, 10, 30 and 90 deg;
  * the elevation of minimum margin and the margin-elevation curve data;
  * the UHF beacon budget at 5 deg and its line-by-line contrast with S-band SAFE;
  * independent checks (second FSPL formula, C/N0 route, published manual table).

Run: python3 analysis/ch03_downlink_budget.py [--json f]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
C = 299_792_458.0
K_DB = -228.6

# E4 breakdown of implementation_loss_db = 2.0 dB [EXTENSION]
E4 = {"coax_and_two_sma_db": 0.5, "rf_switch_db": 0.5, "mismatch_vswr1p5_db": 0.3,
      "modem_implementation_db": 0.7}


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def db(x):
    return 10.0 * math.log10(x)


def cfg():
    ttc = load("subsystems/ttc.yaml")
    orbit = load("orbit.yaml")
    gs = load("planning/ground_stations.yaml")["ground_stations"]
    return ttc, orbit, gs


def slant_range_km(e_deg, h, re):
    e = math.radians(e_deg)
    return math.sqrt((re + h) ** 2 - (re * math.cos(e)) ** 2) - re * math.sin(e)


def nadir_angle_deg(e_deg, h, re):
    return math.degrees(math.asin(re * math.cos(math.radians(e_deg)) / (re + h)))


def fspl_db(d_km, f_hz):
    return 20 * math.log10(4 * math.pi * d_km * 1e3 * f_hz / C)


def atm_loss(z_db, e_deg):
    if e_deg >= 30.0:
        return z_db
    return z_db * math.sin(math.radians(30)) / math.sin(math.radians(e_deg))


def gt_derate(ttc, e_deg):
    if e_deg < 10.0:
        return ttc["gt_derate_below_10deg_db"]
    if e_deg < 30.0:
        return ttc["gt_derate_below_30deg_db"]
    return 0.0


def downlink(ttc, h, re, gt_station, tier, e_deg, sc_gain=None, p_rf_w=None):
    """Return a dict of every line of the downlink design-control table."""
    g = ttc["sc_gain_dbi"] if sc_gain is None else sc_gain
    p = ttc["pa_ref_power_w"] if p_rf_w is None else p_rf_w
    eirp = ttc["eirp_dbw"] + db(p / ttc["pa_ref_power_w"]) + g
    d = slant_range_km(e_deg, h, re)
    L = fspl_db(d, ttc["dl_freq_mhz"] * 1e6)
    la = atm_loss(ttc["atmospheric_loss_db"], e_deg)
    lp = ttc["polarization_loss_db"]
    li = ttc["implementation_loss_db"]
    gt = gt_station - gt_derate(ttc, e_deg)
    cn0 = eirp - L - la - lp - li + gt - K_DB
    ebn0 = cn0 - db(tier["bps"])
    req = ttc["required_eb_n0_db"] - tier["coding_gain_db"]
    return {"eirp_dbw": eirp, "range_km": d, "fspl_db": L, "atm_db": la, "pol_db": lp,
            "impl_db": li, "gt_dbk": gt, "k_db": K_DB, "cn0_dbhz": cn0,
            "rate_dbhz": db(tier["bps"]), "ebn0_db": ebn0, "req_db": req, "margin_db": ebn0 - req,
            "received_isotropic_dbm": eirp - L - la + 30.0}


def beacon(ttc, h, re, e_deg, derate=True):
    b = ttc["beacon"]
    eirp = db(b["rf_power_w"]) + b["sc_gain_dbi"]
    d = slant_range_km(e_deg, h, re)
    L = fspl_db(d, b["dl_freq_mhz"] * 1e6)
    la = atm_loss(b["atmospheric_loss_db"], e_deg)
    gt = b["gs_g_t_db"] - (gt_derate(ttc, e_deg) if derate else 0.0)
    cn0 = eirp - L - la - b["polarization_loss_db"] - b["implementation_loss_db"] + gt - K_DB
    ebn0 = cn0 - db(b["bps"])
    req = b["required_eb_n0_db"] - b["coding_gain_db"]
    return {"eirp_dbw": eirp, "fspl_db": L, "atm_db": la, "pol_db": b["polarization_loss_db"],
            "impl_db": b["implementation_loss_db"], "gt_dbk": gt, "cn0_dbhz": cn0,
            "ebn0_db": ebn0, "req_db": req, "margin_db": ebn0 - req}


def main():
    ttc, orbit, gs = cfg()
    h, re = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
    tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}
    st = {s["name"]: s["g_t_db"] for s in gs}
    out = {}

    # EIRP chain
    pa = db(ttc["pa_ref_power_w"])
    feed = E4["coax_and_two_sma_db"] + E4["rf_switch_db"] + E4["mismatch_vswr1p5_db"]
    out["eirp_chain"] = {
        "pa_output_dbw": pa, "pa_output_dbm": pa + 30,
        "after_coax_dbw": pa - E4["coax_and_two_sma_db"],
        "after_switch_dbw": pa - E4["coax_and_two_sma_db"] - E4["rf_switch_db"],
        "into_patch_dbw": pa - feed,
        "radiated_eirp_physical_dbw": pa - feed + ttc["sc_gain_dbi"],
        "config_eirp_dbw": ttc["eirp_dbw"] + ttc["sc_gain_dbi"],
        "config_impl_loss_db": ttc["implementation_loss_db"],
        "net_config_dbw": ttc["eirp_dbw"] + ttc["sc_gain_dbi"] - ttc["implementation_loss_db"],
        "net_physical_dbw": pa - feed + ttc["sc_gain_dbi"] - E4["modem_implementation_db"],
        "e4": E4, "e4_sum_db": sum(E4.values()),
        "mismatch_check_db": -db(1 - ((1.5 - 1) / (1.5 + 1)) ** 2),
        "vswr_for_0p3db_mismatch": (1 + math.sqrt(1 - 10 ** (-0.03))) / (1 - math.sqrt(1 - 10 ** (-0.03))),
    }

    # design control table HIGH Troll 5 deg
    out["dct_high_troll_5"] = downlink(ttc, h, re, st["Troll"], tiers["HIGH"], 5.0)
    out["dct_safe_iqaluit_5"] = downlink(ttc, h, re, st["Iqaluit"], tiers["SAFE"], 5.0)

    # margins per rung/station/elevation
    m = {}
    for el in (5.0, 10.0, 30.0, 90.0):
        m[f"{el:g}"] = {s: {t: downlink(ttc, h, re, g, tiers[t], el)["margin_db"] for t in tiers}
                        for s, g in st.items()}
    out["margins"] = m
    # minimum over elevation (fine grid), HIGH Troll
    grid = [5.0 + 0.05 * i for i in range(int((90 - 5) / 0.05) + 1)]
    mm = [downlink(ttc, h, re, st["Troll"], tiers["HIGH"], e)["margin_db"] for e in grid]
    k = min(range(len(mm)), key=lambda i: mm[i])
    out["min_margin_high_troll"] = {"elevation_deg": grid[k], "margin_db": mm[k]}
    # discontinuities from the G/T derate steps
    out["step_at_10deg_db"] = (downlink(ttc, h, re, st["Troll"], tiers["HIGH"], 10.0)["margin_db"]
                               - downlink(ttc, h, re, st["Troll"], tiers["HIGH"], 9.999)["margin_db"])
    out["step_at_30deg_db"] = (downlink(ttc, h, re, st["Troll"], tiers["HIGH"], 30.0)["margin_db"]
                               - downlink(ttc, h, re, st["Troll"], tiers["HIGH"], 29.999)["margin_db"])

    # beacon and contrast
    bc = beacon(ttc, h, re, 5.0)
    sf = out["dct_safe_iqaluit_5"]
    out["beacon_5"] = bc
    out["beacon_5_no_derate"] = beacon(ttc, h, re, 5.0, derate=False)
    out["beacon_vs_safe_iqaluit"] = {
        "d_eirp_db": bc["eirp_dbw"] - sf["eirp_dbw"],
        "d_path_db": sf["fspl_db"] - bc["fspl_db"],
        "d_atm_db": sf["atm_db"] - bc["atm_db"],
        "d_pol_db": sf["pol_db"] - bc["pol_db"],
        "d_gt_db": bc["gt_dbk"] - sf["gt_dbk"],
        "sum_db": (bc["eirp_dbw"] - sf["eirp_dbw"]) + (sf["fspl_db"] - bc["fspl_db"])
        + (sf["atm_db"] - bc["atm_db"]) + (sf["pol_db"] - bc["pol_db"]) + (bc["gt_dbk"] - sf["gt_dbk"]),
        "safe_margin_db": sf["margin_db"], "beacon_margin_db": bc["margin_db"],
    }

    # checks
    d5 = slant_range_km(5.0, h, re)
    d10 = slant_range_km(10.0, h, re)
    out["checks"] = {
        "fspl_handbook_5deg_db": 32.45 + 20 * math.log10(ttc["dl_freq_mhz"]) + 20 * math.log10(d5),
        "fspl_dl_10deg_db": fspl_db(d10, ttc["dl_freq_mhz"] * 1e6),
        "fspl_ul_10deg_db": fspl_db(d10, ttc["ul_freq_mhz"] * 1e6),
        "range_10deg_km": d10,
        "manual_fsl_10deg_db": 164.0,
        "manual_margins": {"HIGH_Troll_5": 26.0, "LOW_Iqaluit_5": 38.0, "SAFE_Iqaluit_5": 50.0,
                           "HIGH_Iqaluit_10": 31.6, "HIGH_Iqaluit_90": 43.6},
        "cn0_route_margin_high_troll": out["dct_high_troll_5"]["cn0_dbhz"]
        - (out["dct_high_troll_5"]["req_db"] + out["dct_high_troll_5"]["rate_dbhz"]),
        "nadir_angle_5deg": nadir_angle_deg(5.0, h, re),
        "earth_angular_radius_deg": math.degrees(math.asin(re / (re + h))),
    }
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
