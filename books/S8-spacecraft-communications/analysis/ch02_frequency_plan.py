#!/usr/bin/env python3
"""S8 Chapter 2: EOSAT-1 frequency plan checks.

  1. Coherent 221/240 turnaround (CCSDS 401 sec. 2.6.1) against the configured pair.
  2. Occupied bandwidth per rung, (1 + alpha) x coded symbol rate, and the 99 %
     power bandwidth of the same SRRC-shaped spectrum (numerical integration of
     the raised-cosine power spectrum) as an independent definition.
  3. Position of each emission inside its ITU allocation (edge clearances),
     including Doppler, and a candidate channel pair moved inside the bands.
  4. Oscillator and acquisition budget (TCXO +/-2 ppm [EXTENSION E5]; ageing
     [ASSUMPTION]) against the +/-60 kHz receiver acquisition range (E5).
  5. Path-loss change for moving the UHF beacon to a space-operation channel
     near 400-402 MHz (E12).

Inputs: sim/configs/eosat1 (ttc.yaml, rfsim.yaml) and analysis/ch02_doppler.py
results (rerun here). Run: python3 analysis/ch02_frequency_plan.py [--json f]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("ch02_doppler", HERE.parent / "ch02_doppler.py")
dop = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dop)


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def rc_psd(f, rs, a):
    """Raised-cosine power spectrum (shape of an SRRC-filtered PSK signal), peak 1."""
    f = np.abs(f)
    f1, f2 = (1 - a) * rs / 2, (1 + a) * rs / 2
    out = np.zeros_like(f)
    out[f <= f1] = 1.0
    m = (f > f1) & (f <= f2)
    out[m] = 0.5 * (1 + np.cos(math.pi / (a * rs) * (f[m] - f1)))
    return out


def bw_fraction(rs, a, frac=0.99):
    f = np.linspace(0, rs, 200001)
    p = rc_psd(f, rs, a)
    cum = np.cumsum(p) / np.sum(p)
    return 2 * f[np.searchsorted(cum, frac)]


def main():
    ttc = load("subsystems/ttc.yaml")
    rfsim = load("rfsim.yaml")
    a = rfsim["pipeline"]["rrc_rolloff"]
    ful, fdl = ttc["ul_freq_mhz"], ttc["dl_freq_mhz"]
    fb = ttc["beacon"]["dl_freq_mhz"]
    out = {}

    # 1 coherent turnaround
    out["turnaround"] = {
        "dl_from_ul_mhz": ful * 240 / 221,
        "ul_for_dl_mhz": fdl * 221 / 240,
        "offset_khz": (ful * 240 / 221 - fdl) * 1e3,
        "ratio_configured": fdl / ful,
        "ratio_221_240": 240 / 221,
    }

    # 2 occupied bandwidth
    bw = {}
    for t in ttc["tm_rate_tiers"]:
        conv = 2.0 if t["coding"] == "CONV_RS" else 1.0
        bps = 2.0 if t["modulation"] in ("QPSK", "OQPSK") else 1.0
        rs = t["bps"] * 255 / 223 * 1115 / 1107 * conv / bps
        bw[t["name"]] = {"coded_symbol_rate_sps": rs,
                         "occupied_1plusalpha_khz": rs * (1 + a) / 1e3,
                         "power99_khz": bw_fraction(rs, a) / 1e3,
                         "spectral_eff_bit_per_hz": t["bps"] / (rs * (1 + a))}
    rs_tc = rfsim["pipeline"]["tc_symbol_rate"]
    bw["TC"] = {"coded_symbol_rate_sps": rs_tc, "occupied_1plusalpha_khz": rs_tc * (1 + a) / 1e3,
                "power99_khz": bw_fraction(rs_tc, a) / 1e3}
    out["bandwidth"] = bw
    out["bandwidth_check_99pct_over_1plusalpha"] = bw["LOW"]["power99_khz"] / bw["LOW"]["occupied_1plusalpha_khz"]

    # 3 allocation edges (ITU RR Art. 5: 2025-2110 E-s, 2200-2290 s-E, 435-438 amateur-sat)
    d = dop.main()
    dmax = d["high_pass"]
    dl_half = bw["HIGH"]["occupied_1plusalpha_khz"] / 2
    ul_half = bw["TC"]["occupied_1plusalpha_khz"] / 2
    b_half = 1000 * 255 / 223 * 1115 / 1107 * 2 * (1 + a) / 2 / 1e3   # beacon 1 kbit/s conv+RS BPSK [ASSUMPTION: SRRC 0.35]
    out["edges"] = {
        "dl_lower_edge_clearance_khz": (fdl - 2200.0) * 1e3 - dl_half,
        "dl_lower_edge_with_tcxo_khz": (fdl - 2200.0) * 1e3 - dl_half - 2.0e-6 * fdl * 1e3,
        "dl_fraction_of_power_below_2200": 0.5,
        "ul_lower_edge_clearance_khz": (ful - 2025.0) * 1e3 - ul_half,
        "ul_lower_edge_with_doppler_khz": (ful - 2025.0) * 1e3 - ul_half - dmax["max_doppler_ul_khz"],
        "beacon_lower_edge_clearance_khz": (fb - 435.0) * 1e3 - b_half - 2.0e-6 * fb * 1e3,
        "beacon_upper_edge_clearance_khz": (438.0 - fb) * 1e3 - b_half - 2.0e-6 * fb * 1e3,
    }
    # candidate pair: downlink 2205.0 MHz, coherent uplink
    cand_dl = 2205.0
    cand_ul = cand_dl * 221 / 240
    out["candidate_pair"] = {
        "dl_mhz": cand_dl, "ul_mhz": cand_ul,
        # the downlink emission is defined at the spacecraft: no Doppler, but the TCXO offset
        "dl_edge_clearance_khz": (cand_dl - 2200.0) * 1e3 - dl_half - 2.0e-6 * cand_dl * 1e3,
        # the uplink emission is defined at the station, which pre-compensates Doppler
        "ul_edge_clearance_khz": (cand_ul - 2025.0) * 1e3 - ul_half - dmax["max_doppler_ul_khz"],
        "fspl_change_dl_db": 20 * math.log10(cand_dl / fdl),
        "fspl_change_ul_db": 20 * math.log10(cand_ul / ful),
    }

    # 4 oscillator / acquisition budget
    tcxo_ppm = 2.0            # E5 initial + temperature
    ageing_ppm_yr = 1.0       # [ASSUMPTION] TCXO ageing, first years
    life_yr = 3.0             # eps.yaml design_life_years
    acq = 60.0                # E5 receiver acquisition half-range, kHz
    ul_d = dmax["max_doppler_ul_khz"]
    dl_d = dmax["max_doppler_dl_khz"]
    out["oscillator"] = {
        "tcxo_ul_khz": tcxo_ppm * 1e-6 * ful * 1e3,
        "tcxo_dl_khz": tcxo_ppm * 1e-6 * fdl * 1e3,
        "ageing_eol_ppm": ageing_ppm_yr * life_yr,
        "rx_offset_bol_khz": ul_d + tcxo_ppm * 1e-6 * ful * 1e3,
        "rx_offset_eol_khz": ul_d + (tcxo_ppm + ageing_ppm_yr * life_yr) * 1e-6 * ful * 1e3,
        "rx_margin_bol_khz": acq - (ul_d + tcxo_ppm * 1e-6 * ful * 1e3),
        "rx_margin_eol_khz": acq - (ul_d + (tcxo_ppm + ageing_ppm_yr * life_yr) * 1e-6 * ful * 1e3),
        "ground_rx_search_bol_khz": dl_d + tcxo_ppm * 1e-6 * fdl * 1e3,
        "ground_rx_search_eol_khz": dl_d + (tcxo_ppm + ageing_ppm_yr * life_yr) * 1e-6 * fdl * 1e3,
        "acq_range_khz": acq,
        "obc_clock_drift_ppm_not_rf": 12.0,
    }

    # 5 beacon band move
    out["beacon_move"] = {f"{f:.1f}": 20 * math.log10(fb / f) for f in (400.5, 401.5)}
    out["doppler_ref"] = {"ul_khz": ul_d, "dl_khz": dl_d, "uhf_khz": dmax["max_doppler_uhf_khz"],
                          "dl_rate_hz_s": dmax["max_doppler_rate_dl_hz_s"]}
    out["oscillator"]["ageing_ul_khz"] = ageing_ppm_yr * life_yr * 1e-6 * ful * 1e3
    out["oscillator"]["ageing_dl_khz"] = ageing_ppm_yr * life_yr * 1e-6 * fdl * 1e3
    out["high_fraction_of_90mhz_pct"] = 100 * bw["HIGH"]["occupied_1plusalpha_khz"] / 90000.0
    # chapter problems
    cf = d["closed_form"]
    out["problems"] = {
        "p2_2_xband_doppler_khz": cf["rdot_max_5deg_m_s"] * 8200e6 / 299792458.0 / 1e3,
        "p2_2_xband_rate_hz_s": cf["accel_overhead_sphere_m_s2"] * 8200e6 / 299792458.0,
        "p2_3_uhf_search_khz": dmax["max_doppler_uhf_khz"] + 2e-6 * fb * 1e3,
        "p2_4_ul_for_2245_mhz": 2245.0 * 221 / 240,
        "p2_5_rs_msps": 1e6 / 0.5 / 2 / 1e6,
        "p2_5_occ_mhz": 1e6 / 0.5 / 2 * (1 + a) / 1e6,
        "p2_5_99_mhz": bw_fraction(1e6, a) / 1e6,
        "uhf_vs_s_fspl_db": 20 * math.log10(fdl / fb),
    }
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    x = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2))
    if x.json:
        Path(x.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
