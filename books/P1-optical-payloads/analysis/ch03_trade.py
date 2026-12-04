#!/usr/bin/env python3
"""P1 Chapter 3 -- weighted trade of the EOSAT-1 telescope form (WE 3.3, Figure 3.4).

Candidates: R refractive near-telecentric lens; C catadioptric (on-axis
Cassegrain-type with refractive corrector); T off-axis three-mirror anastigmat.
Weights were fixed before scoring (method of D1 Ch. 4); scores 1-5 with the
evidence recorded in the chapter's Table 3.3.  Sensitivity: each weight in turn
moved by +/-20 % and the set renormalised; a Monte Carlo of 20 000 weight sets
with every weight drawn uniformly within +/-20 %; and Problem 4 (mass weight
doubled).
Run: python3 books/P1-optical-payloads/analysis/ch03_trade.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CRIT = ["Field coverage and image quality over 29.9 deg",
        "Fit in the 1.5U envelope",
        "Mass within 1.1 kg",
        "Filter incidence (telecentricity)",
        "Stray light and obscuration",
        "Focus stability with temperature",
        "Maturity, procurement and cost",
        "Chromatic correction 443-865 nm"]
W = np.array([0.25, 0.15, 0.10, 0.10, 0.10, 0.10, 0.15, 0.05])
CAND = ["R refractive", "C catadioptric", "T off-axis TMA"]
S = np.array([
    # R  C  T
    [5, 2, 3],
    [4, 4, 1],
    [3, 4, 3],
    [5, 3, 3],
    [4, 2, 4],
    [3, 3, 5],
    [4, 3, 2],
    [3, 4, 5],
], dtype=float)
assert abs(W.sum() - 1) < 1e-12

base = W @ S
res = dict(criteria=CRIT, weights=W.tolist(), candidates=CAND, scores=S.tolist(), totals=base.tolist())
# one-at-a-time +/-20 %
oat = []
for i in range(len(W)):
    for sgn in (-1, 1):
        w = W.copy()
        w[i] *= 1 + 0.2 * sgn
        w /= w.sum()
        t = w @ S
        oat.append(dict(criterion=CRIT[i], change=sgn * 20, totals=t.tolist(), winner=CAND[int(np.argmax(t))],
                        margin=float(np.sort(t)[-1] - np.sort(t)[-2])))
res["one_at_a_time"] = oat
# Monte Carlo
rng = np.random.default_rng(2026)
wins = np.zeros(3)
margins = []
for _ in range(20000):
    w = W * rng.uniform(0.8, 1.2, size=W.size)
    w /= w.sum()
    t = w @ S
    wins[np.argmax(t)] += 1
    margins.append(np.sort(t)[-1] - np.sort(t)[-2])
res["mc_win_fraction"] = (wins / wins.sum()).tolist()
res["mc_min_margin"] = float(np.min(margins))
# Problem 4: mass weighted twice as heavily
w = W.copy()
w[2] *= 2
w /= w.sum()
res["P4_mass_x2_totals"] = (w @ S).tolist()
# weight on criterion 1 needed for C to tie R (break-even), others scaled
res["min_oat_margin"] = min(o["margin"] for o in oat)
with open(HERE / "ch03_trade.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2)
print("| Criterion | Weight | R | C | T |")
print("|---|---|---|---|---|")
for c, w_, s in zip(CRIT, W, S):
    print(f"| {c} | {w_:.2f} | {s[0]:.0f} | {s[1]:.0f} | {s[2]:.0f} |")
print(f"| Weighted total | 1.00 | {base[0]:.2f} | {base[1]:.2f} | {base[2]:.2f} |")
print(f"One-at-a-time +/-20 %: winner always {set(o['winner'] for o in oat)}, smallest margin {res['min_oat_margin']:.3f}")
print(f"Monte Carlo win fractions {np.round(res['mc_win_fraction'],4).tolist()}, smallest margin {res['mc_min_margin']:.3f}")
print(f"P4 mass x2 totals {np.round(res['P4_mass_x2_totals'],3).tolist()}")
