#!/usr/bin/env python3
"""S8 Chapter 6: the EOSAT-1 telecommand receiver specification.

Inputs: E5 (EOSAT1_EXTENSIONS.md: T_ant 290 K, front-end loss 0.5 dB, receiver NF
3.5 dB, maximum input -50 dBm), N3 (ground EIRP 53 dBW, uplink losses), ttc.yaml
(2025.0 MHz, 4000 bit/s, 3.0 dBi, losses), orbit.yaml (513 km, R 6371 km).

Computes:
  1  T_sys referred to the receiver input and to the antenna port (two reference
     planes, same G/T: the check);
  2  sensitivity at 4 kbit/s and 9.6 dB; noise floor in a 4 kHz bandwidth;
  3  received power at 5 deg and at zenith (nominal 53 dBW and full 66.0 dBW ground
     EIRP, 6.5 dBi patch peak), dynamic range against sensitivity and -50 dBm;
  4  uplink Eb/N0 and margin with the cascade T_sys (against N3's 800 K route);
  5  a superheterodyne line-up meeting NF 3.5 dB (Friis), with cumulative gain,
     NF and signal level per stage for Figure 6.2 [ASSUMPTION line-up values];
  6  image frequencies for candidate IFs and the IF that would put the image on the
     own downlink;
  7  diplexer rejection needed so the 2 W downlink stays 10 dB below an assumed
     -20 dBm LNA input compression point.
Run: python3 analysis/ch06_receiver_spec.py  (writes ch06_receiver_spec.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
C = 299_792_458.0
K_DB = -228.6
T0 = 290.0

# E5 values
T_ANT, L_FE_DB, NF_DB, MAX_IN_DBM = 290.0, 0.5, 3.5, -50.0
EBN0_REQ = 9.6
GS_EIRP_NOM, GS_EIRP_FULL = 53.0, 66.0        # N3 and N3 check (1)
PATCH_PEAK_DBI = 6.5                          # E2
LNA_P1DB_IN_DBM = -20.0   # [ASSUMPTION] input 1 dB compression of the LNA


def db(x):
    return 10 * math.log10(x)


def lin(x):
    return 10 ** (x / 10)


def slant(e_deg, h, r):
    e = math.radians(e_deg)
    return math.sqrt((r + h) ** 2 - (r * math.cos(e)) ** 2) - r * math.sin(e)


def fspl(d_km, f_hz):
    return 20 * math.log10(4 * math.pi * d_km * 1e3 * f_hz / C)


def atm(e_deg, zen):
    return zen if e_deg >= 30 else zen * math.sin(math.radians(30)) / math.sin(math.radians(e_deg))


def main():
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    orb = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
    f = ttc["ul_freq_mhz"] * 1e6
    rb = ttc["tc_uplink_rate_bps"]
    g = ttc["sc_gain_dbi"]
    h = orb.get("altitude_km", 513.0)
    re = orb.get("earth_radius_km", 6371.0)
    l_pol, l_impl, l_atm0 = ttc["polarization_loss_db"], ttc["implementation_loss_db"], ttc["atmospheric_loss_db"]

    r = {}
    L = lin(L_FE_DB)
    t_rx = T0 * (lin(NF_DB) - 1)
    t_in = T_ANT / L + T0 * (1 - 1 / L) + t_rx          # at receiver input
    t_port = T_ANT + T0 * (L - 1) + L * t_rx            # at antenna port
    r.update(T_rx=t_rx, T_sys_rx_input=t_in, T_sys_ant_port=t_port)
    r["GT_rx_input"] = (g - L_FE_DB) - db(t_in)
    r["GT_ant_port"] = g - db(t_port)
    r["GT_manual_800K"] = g - db(800.0)

    # sensitivity and noise floor (receiver input)
    r["noise_density_dbm_hz"] = K_DB + db(t_in) + 30
    r["noise_4khz_dbm"] = r["noise_density_dbm_hz"] + db(4000)
    r["sensitivity_dbm"] = EBN0_REQ + r["noise_density_dbm_hz"] + db(rb)

    # received power
    d5, dz = slant(5, h, re), h
    common = lambda eirp, d, e, gain: eirp - fspl(d, f) - atm(e, l_atm0) - l_pol - l_impl + gain + 30
    r["slant_5_km"] = d5
    r["fspl_5"] = fspl(d5, f)
    r["fspl_zen"] = fspl(dz, f)
    r["prx_port_5deg_dbm"] = common(GS_EIRP_NOM, d5, 5, g)
    r["prx_in_5deg_dbm"] = r["prx_port_5deg_dbm"] - L_FE_DB
    r["prx_in_zen_nom_dbm"] = common(GS_EIRP_NOM, dz, 90, g) - L_FE_DB
    r["prx_in_zen_full_peak_dbm"] = common(GS_EIRP_FULL, dz, 90, PATCH_PEAK_DBI) - L_FE_DB
    r["headroom_to_max_db"] = MAX_IN_DBM - r["prx_in_zen_full_peak_dbm"]
    r["dynamic_range_db"] = MAX_IN_DBM - r["sensitivity_dbm"]
    r["signal_span_db"] = r["prx_in_zen_full_peak_dbm"] - r["prx_in_5deg_dbm"]
    r["margin_over_sens_5deg_db"] = r["prx_in_5deg_dbm"] - r["sensitivity_dbm"]

    # uplink Eb/N0 with cascade T_sys
    cn0 = GS_EIRP_NOM - fspl(d5, f) - atm(5, l_atm0) - l_pol - l_impl + r["GT_rx_input"] - K_DB
    r["cn0_cascade"] = cn0
    r["ebn0_cascade"] = cn0 - db(rb)
    r["margin_cascade"] = r["ebn0_cascade"] - EBN0_REQ
    cn0_800 = GS_EIRP_NOM - fspl(d5, f) - atm(5, l_atm0) - l_pol - l_impl + r["GT_manual_800K"] - K_DB
    r["ebn0_800K"] = cn0_800 - db(rb)

    # superhet line-up [ASSUMPTION values typical of S-band receiver parts]
    lineup = [("LNA", 15.0, 1.6), ("Band-pass filter", -2.0, 2.0), ("Gain block", 15.0, 3.0),
              ("Mixer", -7.5, 7.5), ("IF filter (SAW)", -6.0, 6.0), ("IF amplifier + AGC", 30.0, 5.0)]
    G = 1.0
    F = 1.0
    t_ext = T_ANT / L + T0 * (1 - 1 / L)     # noise temperature presented to the LNA
    level = r["prx_in_5deg_dbm"]
    stages = []
    for name, gdb, nfdb in lineup:
        F = F + (lin(nfdb) - 1) / G
        G *= lin(gdb)
        level += gdb
        stages.append({"stage": name, "gain_db": gdb, "nf_db": nfdb, "cum_gain_db": db(G),
                       "cum_nf_db": db(F), "signal_dbm": level,
                       "noise_dbm_4khz": K_DB + 30 + db(4000) + db(t_ext + T0 * (F - 1)) + db(G)})
    r["lineup"] = stages
    r["lineup_nf_db"] = db(F)
    r["lineup_nf_lna_only_db"] = 1.6

    # image frequencies
    imgs = []
    for if_mhz in (70.0, 87.5, 140.0, 240.0):
        imgs.append({"if_mhz": if_mhz, "lo_high": 2025 + if_mhz, "image_high": 2025 + 2 * if_mhz,
                     "lo_low": 2025 - if_mhz, "image_low": 2025 - 2 * if_mhz})
    r["images"] = imgs
    r["if_putting_image_on_downlink_mhz"] = (ttc["dl_freq_mhz"] - ttc["ul_freq_mhz"]) / 2

    # diplexer rejection to protect LNA from own transmitter
    p_tx_dbm = 10 * math.log10(ttc["pa_ref_power_w"] * 1e3)
    r["p_tx_dbm"] = p_tx_dbm
    r["diplexer_rejection_for_blocking_db"] = p_tx_dbm - (LNA_P1DB_IN_DBM - 10.0)
    r["tx_rx_separation_mhz"] = ttc["dl_freq_mhz"] - ttc["ul_freq_mhz"]

    json.dump(r, open(OUT, "w"), indent=1)
    for k, v in r.items():
        if isinstance(v, float):
            print(f"{k:34s} {v:10.2f}")
    for s in stages:
        print(f"  {s['stage']:20s} G {s['gain_db']:6.1f} NF {s['nf_db']:4.1f} | cumG {s['cum_gain_db']:6.1f} cumNF {s['cum_nf_db']:5.2f} sig {s['signal_dbm']:7.1f} noise {s['noise_dbm_4khz']:7.1f}")
    for i in imgs:
        print("  image", i)


if __name__ == "__main__":
    main()
