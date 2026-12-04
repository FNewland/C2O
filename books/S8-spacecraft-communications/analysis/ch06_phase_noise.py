#!/usr/bin/env python3
"""S8 Chapter 6: oscillator phase noise, carrier-loop jitter and the BPSK loss it costs;
plus the coherent-ranging and redundancy numbers of Worked Examples 6.4 and 6.5.

Phase noise model: the Wiener (random-walk) phase that rfsim.yaml uses
(channel.phase_noise_linewidth_hz = 10 Hz, Lorentzian linewidth dnu). Two-sided
phase PSD S(f) = dnu / (2 pi f^2); variance of the phase change over tau is
2 pi dnu tau (route 1). Residual jitter after a first-order loop of noise
bandwidth B_L: sigma^2 = pi dnu / (4 B_L) (closed form, route 1), checked by
numerical integration of S(f)|1 - H(f)|^2 (route 2). Thermal jitter B_L / (C/N0).

BPSK loss: Eb/N0 needed for BER 1e-5 averaged over a Gaussian phase error
(numerical, route 1) against the small-angle estimate 10 log10(e) sigma^2 dB
(route 2).

Ranging: coherent 240/221 uplink for the 2200.0 MHz downlink; two-way Doppler to
range-rate conversion; range error from a group-delay calibration error.
Redundancy: 3-year reliability of one unit, of a cold-standby pair with perfect
switching [ASSUMPTION lambda = 2e-6 /h per unit, illustrative], and contacts lost
while the 24 h command-loss timer runs (51.5 contacts/day, sim/tools/power_budget.py).
Run: python3 analysis/ch06_phase_noise.py  (writes ch06_phase_noise.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import erfc

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
C = 299_792_458.0
LAMBDA_PER_H = 2e-6          # [ASSUMPTION] unit failure rate, illustrative
LIFE_H = 3 * 8766.0
CONTACTS_PER_DAY = 51.5      # sim/tools/power_budget.py contact_stats (O1 NUMBER_LOG)


def ber_bpsk_phase(ebn0_db, sigma):
    if sigma == 0:
        return 0.5 * erfc(math.sqrt(10 ** (ebn0_db / 10)))
    x, w = np.polynomial.hermite.hermgauss(60)
    phi = math.sqrt(2) * sigma * x
    g = 10 ** (ebn0_db / 10)
    return float((w * 0.5 * erfc(np.sqrt(g) * np.cos(phi))).sum() / math.sqrt(math.pi))


def req(sigma, target=1e-5):
    f = lambda e: math.log10(max(ber_bpsk_phase(e, sigma), 1e-300)) + 5
    if f(40) > 0:
        return float("inf")          # irreducible error floor above the target
    return brentq(f, 5, 40)


def main():
    rf = yaml.safe_load(open(CFG / "rfsim.yaml", encoding="utf-8"))
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    dnu = rf["channel"]["phase_noise_linewidth_hz"]
    rb = ttc["tc_uplink_rate_bps"]
    r = {"linewidth_hz": dnu}
    r["per_symbol_var_rad2"] = 2 * math.pi * dnu / rb
    r["per_symbol_rms_deg"] = math.degrees(math.sqrt(r["per_symbol_var_rad2"]))
    base = req(0.0)
    r["req_no_phase_err_db"] = base
    cases = []
    for lw in (1.0, 10.0, 100.0):
        for bl in (30.0, 100.0, 300.0):
            var_closed = math.pi * lw / (4 * bl)
            fc = 4 * bl / (2 * math.pi)
            S = lambda f: lw / (2 * math.pi) / (f ** 2 + fc ** 2)    # S(f)|1-H|^2 (first-order loop)
            var_num = 2 * quad(S, 0, np.inf)[0]
            var_th = bl / 10 ** (85.7 / 10)
            sig = math.sqrt(var_closed + var_th)
            loss = req(sig) - base
            cases.append({"linewidth": lw, "B_L": bl, "var_closed": var_closed, "var_numeric": var_num,
                          "rms_deg": math.degrees(sig), "loss_db": loss,
                          "loss_small_angle_db": 10 * math.log10(math.e) * sig ** 2})
    r["cases"] = cases
    # curve for a figure: loss vs B_L at three linewidths
    bls = np.logspace(1, 3.3, 40)
    r["curve_bl"] = bls.tolist()
    for lw in (1.0, 10.0, 100.0):
        r[f"curve_loss_{int(lw)}"] = [req(math.sqrt(math.pi * lw / (4 * b) + b / 10 ** 8.57)) - base for b in bls]

    # ranging / coherent transponder
    f_dl = ttc["dl_freq_mhz"]
    r["coherent_uplink_mhz"] = f_dl * 221 / 240
    r["coherent_dl_from_2025_mhz"] = ttc["ul_freq_mhz"] * 240 / 221
    r["rr_error_per_hz_two_way_mm_s"] = 1e3 * C * 1.0 / (2 * f_dl * 1e6)
    r["range_error_per_ns_m"] = C * 1e-9 / 2
    chip_rate = 1e6   # [ASSUMPTION] illustrative PN chip rate
    r["chip_length_two_way_m"] = C / chip_rate
    r["one_way_per_chip_m"] = C / chip_rate / 2

    # redundancy
    lt = LAMBDA_PER_H * LIFE_H
    r["R_single"] = math.exp(-lt)
    r["R_cold_pair"] = math.exp(-lt) * (1 + lt)
    r["unrel_pair"] = 1 - r["R_cold_pair"]
    r["unrel_pair_limit"] = lt ** 2 / 2
    r["contacts_lost_24h"] = CONTACTS_PER_DAY * ttc["cmd_loss_switch_timeout_s"] / 86400

    json.dump(r, open(OUT, "w"), indent=1, default=str)
    print(f"linewidth {dnu} Hz; per-symbol rms phase step at {rb} sym/s: {r['per_symbol_rms_deg']:.2f} deg")
    print(f"required Eb/N0 no phase error {base:.2f} dB")
    for c in cases:
        print(f"  lw {c['linewidth']:5.0f} B_L {c['B_L']:5.0f}: var {c['var_closed']:.4f} (num {c['var_numeric']:.4f}) rms {c['rms_deg']:.2f} deg loss {c['loss_db']:.3f} dB (small-angle {c['loss_small_angle_db']:.3f})")
    print(f"coherent uplink for 2200 MHz: {r['coherent_uplink_mhz']:.3f} MHz; DL from 2025: {r['coherent_dl_from_2025_mhz']:.3f} MHz")
    print(f"range-rate error per Hz (two-way, 2200 MHz): {r['rr_error_per_hz_two_way_mm_s']:.1f} mm/s; range error per ns: {r['range_error_per_ns_m']:.3f} m; chip (1 Mcps) one-way {r['one_way_per_chip_m']:.0f} m")
    print(f"R single {r['R_single']:.4f}, cold pair {r['R_cold_pair']:.5f}; contacts lost during 24 h timer {r['contacts_lost_24h']:.1f}")


if __name__ == "__main__":
    main()
