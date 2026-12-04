#!/usr/bin/env python3
"""S8 Chapter 3: EOSAT-1 S-band telecommand uplink from the spacecraft side.

Inputs: manual/05_ttc.md sec. 3.1 (ground EIRP 53 dBW, S/C T_sys 800 K, 3 dBi,
required Eb/N0 9.6 dB), ttc.yaml (frequencies, losses, 4 kbit/s), E5 (NF chain,
via ch03_tsys_cascade.py), rfsim.yaml (fixed 25 dB uplink Eb/N0).

Prints the uplink design-control table at 5 deg, margins with 800 K and with
the E5 T_sys, received power at the spacecraft at 5 deg and at zenith, the
receiver sensitivity and the dynamic range used, the ground EIRP that would
give the manual's "> 6 dB" margin, and the 9 m dish check of the 53 dBW figure.

Run: python3 analysis/ch03_uplink_budget.py [--json f]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve()


def _imp(name):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


dl = _imp("ch03_downlink_budget")
ts = _imp("ch03_tsys_cascade")
C = 299_792_458.0
K_DB = -228.6
GS_EIRP = 53.0
T_MANUAL = 800.0
MAX_INPUT_DBM = -50.0     # E5


def db(x):
    return 10 * math.log10(x)


def uplink(ttc, h, re, e_deg, tsys, eirp=GS_EIRP):
    d = dl.slant_range_km(e_deg, h, re)
    L = dl.fspl_db(d, ttc["ul_freq_mhz"] * 1e6)
    la = dl.atm_loss(ttc["atmospheric_loss_db"], e_deg)
    lp, li = ttc["polarization_loss_db"], ttc["implementation_loss_db"]
    gt = ttc["sc_gain_dbi"] - db(tsys)
    cn0 = eirp - L - la - lp - li + gt - K_DB
    ebn0 = cn0 - db(ttc["tc_uplink_rate_bps"])
    prx = eirp - L - la - lp - li + ttc["sc_gain_dbi"] + 30.0     # dBm at antenna port, losses incl.
    prx_noimpl = eirp - L - la - lp + ttc["sc_gain_dbi"] + 30.0
    return {"eirp_dbw": eirp, "range_km": d, "fspl_db": L, "atm_db": la, "pol_db": lp, "impl_db": li,
            "gt_dbk": gt, "cn0_dbhz": cn0, "rate_dbhz": db(ttc["tc_uplink_rate_bps"]),
            "ebn0_db": ebn0, "margin_db": ebn0 - ttc["required_eb_n0_db"],
            "prx_port_dbm_with_impl": prx, "prx_port_dbm": prx_noimpl}


def main():
    ttc, orbit, gs = dl.cfg()
    h, re = float(orbit["altitude_km"]), float(orbit["earth_radius_km"])
    tsr = ts.main()
    t_e5_port = tsr["E5_290K"]["tsys_antenna_port_k"]
    t_e5_in = tsr["E5_290K"]["tsys_rx_input_k"]
    out = {}
    out["ul_5_800K"] = uplink(ttc, h, re, 5.0, T_MANUAL)
    out["ul_5_e5_port"] = uplink(ttc, h, re, 5.0, t_e5_port)
    out["ul_90_800K"] = uplink(ttc, h, re, 90.0, T_MANUAL)
    req = ttc["required_eb_n0_db"]
    # ground EIRP that would leave only the manual's 6 dB
    out["eirp_for_6db_margin_dbw"] = GS_EIRP - (out["ul_5_800K"]["margin_db"] - 6.0)
    out["eirp_gap_to_53_db"] = out["ul_5_800K"]["margin_db"] - 6.0
    # dish check
    eta = 0.55   # [ASSUMPTION] aperture efficiency
    g9 = db(eta * (math.pi * 9.0 * ttc["ul_freq_mhz"] * 1e6 / C) ** 2)
    g73 = db(eta * (math.pi * 7.3 * ttc["ul_freq_mhz"] * 1e6 / C) ** 2)
    out["dish"] = {"g9m_dbi": g9, "g7p3m_dbi": g73, "eirp_full_200w_9m_dbw": db(200) + g9,
                   "backoff_implied_db": db(200) + g9 - GS_EIRP,
                   "hpa_power_for_53dbw_9m_w": 10 ** ((GS_EIRP - g9) / 10)}
    # sensitivity at receiver input (E5 T_sys at receiver input, 4 kbit/s, 9.6 dB)
    sens = K_DB + db(t_e5_in) + db(ttc["tc_uplink_rate_bps"]) + req + 30.0
    # received power at receiver input = port power - 0.5 dB front-end loss
    p5 = out["ul_5_800K"]["prx_port_dbm"] - 0.5
    p90 = out["ul_90_800K"]["prx_port_dbm"] - 0.5
    p90_full = p90 + (out["dish"]["eirp_full_200w_9m_dbw"] - GS_EIRP)
    out["receiver"] = {
        "sensitivity_dbm": sens,
        "prx_input_5deg_dbm": p5, "prx_input_zenith_dbm": p90,
        "prx_input_zenith_full_hpa_dbm": p90_full,
        "max_input_dbm": MAX_INPUT_DBM,
        "headroom_full_hpa_db": MAX_INPUT_DBM - p90_full,
        "span_used_db": p90 - p5,
        "above_sensitivity_5deg_db": p5 - sens,
        "noise_floor_4khz_dbm": K_DB + db(t_e5_in) + db(4000) + 30.0,
    }
    out["rfsim_fixed_uplink_ebn0_db"] = 25.0
    out["manual_claim_margin_db"] = "> 6"
    out["check_n3"] = {"gt_800": 3.0 - db(800.0), "margin_n3": 39.7, "cn0_n3": 85.3}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
