#!/usr/bin/env python3
"""S6 Chapter 2, WE2.2: weighted trade of a CAN-based and a SpaceWire-based OBDH
architecture for EOSAT-1, with bus-load inputs and weight sensitivity.

Inputs: hk_structures.yaml (packet sizes and rates, as ch01_hk_data_rate.py),
E6 (CAN 1 Mbit/s), GR712RC interface set [GR712RC], SpaceWire character format
[ECSS-E-ST-50-12C-R1]. Weights and scores are stated in Table 2.5 of the chapter;
the scores are engineering judgements with the evidence given in the text.
"""
from __future__ import annotations

import math
import struct
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
hk = yaml.safe_load(open(CFG / "telemetry/hk_structures.yaml", encoding="utf-8"))
OVERHEAD = 19   # 6 primary + 9 secondary + 2 SID + 2 CRC, as ch01_hk_data_rate.py (SID is two octets)

# --- CAN frame arithmetic (classical CAN, 11-bit identifier) -------------------
def can_frame_bits(n_bytes: int, worst_stuff: bool = True) -> int:
    fixed = 1 + 11 + 1 + 1 + 1 + 4 + 15 + 1 + 2 + 7 + 3   # SOF..IFS without data = 47
    stuffable = 1 + 11 + 1 + 1 + 1 + 4 + 8 * n_bytes + 15  # SOF..CRC
    stuff = (stuffable - 1) // 4 if worst_stuff else 0
    return fixed + 8 * n_bytes + stuff

CAN_RATE = 1.0e6   # bit/s, E6
f8 = can_frame_bits(8)
f8_best = can_frame_bits(8, False)
print(f"CAN 8-byte frame: {f8_best} bits no stuffing, {f8} bits worst-case stuffing; "
      f"payload efficiency {64/f8:.3f}-{64/f8_best:.3f}")
print(f"CAN payload capacity at 1 Mbit/s: {CAN_RATE*64/f8/1e3:.0f}-{CAN_RATE*64/f8_best/1e3:.0f} kbit/s")

load_bits = 0.0
load_best = 0.0
pkt_bits = 0.0
for s in hk["structures"]:
    size = sum(struct.calcsize("<" + p["pack_format"]) for p in s["parameters"]) + OVERHEAD
    nfull, rem = divmod(size, 8)
    bits = nfull * can_frame_bits(8) + (can_frame_bits(rem) if rem else 0)
    bits_b = nfull * can_frame_bits(8, False) + (can_frame_bits(rem, False) if rem else 0)
    load_bits += bits / s["interval_s"]
    load_best += bits_b / s["interval_s"]
    pkt_bits += size * 8 / s["interval_s"]
print(f"All HK on one CAN bus: {pkt_bits:.0f} bit/s of packets -> {load_best:.0f}-{load_bits:.0f} bit/s on the wire,"
      f" bus load {load_best/CAN_RATE*100:.2f}-{load_bits/CAN_RATE*100:.2f} %")
print(f"Check: packet bits x (135/64) = {pkt_bits*f8/64:.0f} bit/s (approximation: every frame full; short last frames carry more overhead, so the exact figure is a little higher)")

# --- SpaceWire --------------------------------------------------------------
SPW_RATE = 100e6   # bit/s per link, below the GR712RC 200 Mbit/s port limit
spw_eff = 8 / 10   # data character = 10 bits (parity, flag, 8 data)
print(f"SpaceWire {SPW_RATE/1e6:.0f} Mbit/s link: data capacity {SPW_RATE*spw_eff/1e6:.0f} Mbit/s; "
      f"HK load {pkt_bits/(SPW_RATE*spw_eff)*100:.4f} %")

# --- Harness conductors -----------------------------------------------------
NODES = 7   # EPS/PDU, AOCS, TCS, TTC, payload, propulsion, GPS: units on CAN in manual 04 §3.6 (assumption on count)
can_cond = 2 * 2          # two buses x (CAN_H, CAN_L) daisy-chained past every node
spw_cond = NODES * 8 * 2  # point-to-point: 4 differential pairs per link, nominal + redundant link
print(f"Signal conductors along the stack: dual CAN {can_cond} (multidrop) vs SpaceWire {spw_cond} "
      f"({NODES} nodes x 8 wires x 2 for redundancy)")
print(f"SpaceWire ports needed with redundancy: {2*NODES} vs 6 on the GR712RC -> router required")

# --- Weighted scoring -------------------------------------------------------
criteria = ["Throughput margin", "Power", "Harness mass and routing",
            "Fault containment", "Subsystem availability", "Integration effort"]
w = np.array([0.10, 0.20, 0.15, 0.20, 0.20, 0.15])
score = {"CAN": np.array([4, 5, 5, 2, 4, 4]),
         "SpaceWire": np.array([5, 2, 2, 4, 2, 3])}
assert abs(w.sum() - 1) < 1e-12
tot = {k: float(w @ v) for k, v in score.items()}
print("\nWeighted scores (1-5 scale):", {k: round(v, 2) for k, v in tot.items()})
for c, wi, a, b in zip(criteria, w, score["CAN"], score["SpaceWire"]):
    print(f"  {c:<26} w={wi:.2f}  CAN {a}  SpW {b}")

# one-at-a-time +/-20 % on each weight, renormalised
print("\nOne-at-a-time +/-20 % weight changes:")
flips = 0
min_margin = 9
for i, c in enumerate(criteria):
    for f in (0.8, 1.2):
        ww = w.copy(); ww[i] *= f; ww /= ww.sum()
        d = float(ww @ score["CAN"] - ww @ score["SpaceWire"])
        min_margin = min(min_margin, d)
        flips += d < 0
print(f"  winner changes in {flips} of {2*len(criteria)} cases; smallest CAN lead {min_margin:.2f}")

# weight needed on fault containment for SpaceWire to win (others scaled)
for x in np.linspace(0.2, 0.95, 1501):
    ww = w.copy(); rest = 1 - w[3]; ww = ww * (1 - x) / rest; ww[3] = x
    if ww @ score["SpaceWire"] > ww @ score["CAN"]:
        print(f"SpaceWire wins only if fault containment weight >= {x:.2f}")
        break

# random weights: Dirichlet around the baseline
rng = np.random.default_rng(7)
W = rng.dirichlet(w * 50, 100_000)
win = np.mean(W @ score["CAN"] > W @ score["SpaceWire"])
print(f"Random weights (Dirichlet, concentration 50, 1e5 draws): CAN wins {win*100:.1f} %")
Wu = rng.dirichlet(np.ones(6), 100_000)
print(f"Uniform random weights (1e5 draws): CAN wins {np.mean(Wu @ score['CAN'] > Wu @ score['SpaceWire'])*100:.1f} %")

# ---------------- Problem answers ----------------
print("\nProblems")
print(f"P2.4 SpaceWire signal conductors, 7 nodes, no redundancy: {NODES*8}; with redundancy {spw_cond}")
print(f"P2.6 all HK on CAN at 500 kbit/s: load {load_best/5e5*100:.2f}-{load_bits/5e5*100:.2f} %")
