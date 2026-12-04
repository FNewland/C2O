#!/usr/bin/env python3
"""P2 Chapter 2 -- Friis noise cascade of the EOSAT-1/AIS front end (WE2.1)
and the cable-loss comparison of problem 4.4 / 2.x.

Stages (E3, MC-PSA4, AD9361):
  antenna (T_ant 290 K) -> cable 0.3 dB [ASSUMPTION] -> LNA (NF 0.75 dB, gain
  interpolated from the PSA4-5043+ table at 161.975 MHz) -> SAW 2 dB
  [ASSUMPTION] -> AD9361 receiver (NF 2 dB, data sheet).
Two orders are compared: SAW after the LNA (E3 baseline) and SAW before it.

Run:  python3 analysis/ch02_cascade.py [--json]
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np

T0 = 290.0
F = 161.975e6

# PSA4-5043+ typical, 5 V (MC-PSA4 data sheet): freq MHz -> (NF dB, gain dB, OP1dB dBm, OIP3 dBm)
PSA4 = {50: (0.73, 25.4, 18.9, 31.0), 500: (0.65, 22.1, 19.3, 32.1),
        1000: (0.75, 18.4, 19.8, 33.5), 2000: (0.98, 13.3, 20.7, 32.7),
        3000: (1.1, 10.2, 21.2, 33.6), 4000: (1.44, 8.0, 21.5, 32.6)}


def psa4(f_mhz, idx):
    """Interpolate a PSA4 column linearly in log(frequency)."""
    fs = np.array(sorted(PSA4))
    vals = np.array([PSA4[f][idx] for f in fs])
    return float(np.interp(math.log10(f_mhz), np.log10(fs), vals))


def db2lin(x):
    return 10 ** (x / 10)


def stage_loss(L_db, T_phys=T0):
    """Passive loss at physical temperature T_phys: gain 1/L, Te = (L-1) T_phys."""
    L = db2lin(L_db)
    return {"name": f"loss {L_db} dB", "G": 1 / L, "Te": (L - 1) * T_phys}


def stage_amp(nf_db, g_db, name):
    return {"name": name, "G": db2lin(g_db), "Te": T0 * (db2lin(nf_db) - 1)}


def cascade(stages, t_ant):
    """Return T_sys referred to the antenna terminal, and each stage's contribution."""
    g_before = 1.0
    contrib = []
    for s in stages:
        c = s["Te"] / g_before
        contrib.append((s["name"], c))
        g_before *= s["G"]
    t_rx = sum(c for _, c in contrib)
    return t_ant + t_rx, contrib, g_before


def cascade_nf_db(stages):
    """Second route: Friis in noise-factor form F = F1 + (F2-1)/G1 + ..."""
    Ftot, g = 0.0, 1.0
    for i, s in enumerate(stages):
        Fi = 1 + s["Te"] / T0
        Ftot += Fi if i == 0 else (Fi - 1) / g
        g *= s["G"]
    return 10 * math.log10(Ftot)


R = {}
NF_LNA = 0.75                          # E3 (conservative; data sheet 0.73 at 50 MHz)
G_LNA = psa4(F / 1e6, 1)
R["lna_gain_interp_db"] = G_LNA
R["lna_nf_interp_db"] = psa4(F / 1e6, 0)
R["lna_op1db_interp_dbm"] = psa4(F / 1e6, 2)
R["lna_oip3_interp_dbm"] = psa4(F / 1e6, 3)
T_ANT = 290.0
cable = stage_loss(0.3)
saw = stage_loss(2.0)
lna = stage_amp(NF_LNA, G_LNA, "LNA")
rfic = stage_amp(2.0, 0.0, "AD9361")

configs = {
    "lna_only": [lna],
    "baseline_cable_lna_saw_rfic": [cable, lna, saw, rfic],
    "saw_first_cable_saw_lna_rfic": [cable, saw, lna, rfic],
    "ideal_filter_cable_lna_rfic": [cable, lna, stage_loss(1e-9), rfic],
}
for k, st in configs.items():
    tsys, contrib, gtot = cascade(st, T_ANT)
    R[k] = {"t_sys_k": tsys, "t_rx_k": tsys - T_ANT,
            "nf_cascade_db": cascade_nf_db(st),
            "check_nf_from_te_db": 10 * math.log10(1 + (tsys - T_ANT) / T0),
            "noise_dbm_25k": -228.6 + 10 * math.log10(tsys) + 10 * math.log10(25e3) + 30,
            "gain_db": 10 * math.log10(gtot),
            "contrib_k": {n: c for n, c in contrib}}
base = R["baseline_cable_lna_saw_rfic"]
first = R["saw_first_cable_saw_lna_rfic"]
R["saw_first_penalty_db"] = 10 * math.log10(first["t_sys_k"] / base["t_sys_k"])
R["baseline_vs_lna_only_db"] = 10 * math.log10(base["t_sys_k"] / R["lna_only"]["t_sys_k"])
# horizon C/N with the full cascade (H1 Pr at horizon)
PR_HOR = -109.9928
for k in ("baseline_cable_lna_saw_rfic", "saw_first_cable_saw_lna_rfic", "lna_only"):
    R[k]["cn_horizon_db"] = PR_HOR - R[k]["noise_dbm_25k"]

# Low-noise limit: with a very cold antenna the cable and filter matter more
R["cold_antenna_100K"] = {}
for k, st in configs.items():
    tsys, _, _ = cascade(st, 100.0)
    R["cold_antenna_100K"][k] = tsys

R["p22_cold_penalty_db"] = 10 * math.log10(R["cold_antenna_100K"]["saw_first_cable_saw_lna_rfic"] / R["cold_antenna_100K"]["baseline_cable_lna_saw_rfic"])
R["rfic_behind_lna_only_k"] = rfic["Te"] / lna["G"]

# Problem 4.4: 0.3 dB cable before the LNA at 160 MHz (T_ant 290 K, Earth)
# and at 1.6 GHz (zenith GNSS antenna, T_ant 100 K [ASSUMPTION])
def cable_effect(f_mhz, t_ant):
    lna_f = stage_amp(psa4(f_mhz, 0), psa4(f_mhz, 1), "LNA")
    t_without, _, _ = cascade([lna_f, rfic], t_ant)
    t_with, _, _ = cascade([cable, lna_f, rfic], t_ant)
    return {"t_without_k": t_without, "t_with_k": t_with,
            "penalty_db": 10 * math.log10(t_with / t_without)}
R["p44_cable_160MHz_290K"] = cable_effect(160.0, 290.0)
R["p44_cable_1600MHz_100K"] = cable_effect(1600.0, 100.0)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=2))
    else:
        for k, v in R.items():
            if isinstance(v, dict):
                print(f"== {k}")
                for kk, vv in v.items():
                    if isinstance(vv, dict):
                        print(f"   {kk}: " + ", ".join(f"{a}={b:.2f}" for a, b in vv.items()))
                    else:
                        print(f"   {kk:28s} {vv:.4f}")
            else:
                print(f"{k:32s} {v:.4f}")
