#!/usr/bin/env python3
"""S7 Chapter 4 -- platform trade study for the EOSAT-1 OBC (worked example 4.3).

Weighted-sum trade of bare metal, FreeRTOS, RTEMS and Linux.  Weights were
fixed before scoring (they are listed first in the chapter).  Scores 1-5 are
engineering judgement [ASSUMPTION], each justified in the chapter text.
Sensitivity: (a) each weight moved by +/-20 % with renormalisation;
(b) 20 000 random weight vectors drawn from a flat Dirichlet distribution
(seed 7): fraction of draws each option wins.
Writes ch04_platform_trade.json.
"""
from __future__ import annotations
import json, random
from pathlib import Path
HERE = Path(__file__).resolve().parent

CRIT = [  # name, weight (%)
    ("Timing determinism", 25), ("Heritage and qualification evidence on LEON3", 20),
    ("Framework and driver support (cFS, F Prime, GRLIB drivers)", 15),
    ("Footprint and boot time", 10), ("Licence and reuse cost", 10),
    ("Team effort and skills", 10), ("Observability and debugging", 10)]
OPTS = ["Bare metal", "FreeRTOS", "RTEMS", "Linux"]
SCORE = {  # per criterion, per option
    "Timing determinism":                                  [5, 4, 4, 2],
    "Heritage and qualification evidence on LEON3":        [3, 2, 5, 2],
    "Framework and driver support (cFS, F Prime, GRLIB drivers)": [1, 3, 5, 4],
    "Footprint and boot time":                             [5, 5, 4, 1],
    "Licence and reuse cost":                              [5, 5, 4, 3],
    "Team effort and skills":                              [2, 4, 3, 4],
    "Observability and debugging":                         [2, 3, 4, 5]}

def total(w):
    s = sum(w.values())
    return [round(sum(w[c] / s * SCORE[c][i] for c in w), 3) for i in range(len(OPTS))]

W = dict(CRIT)
assert sum(W.values()) == 100
base = total(W)
out = {"criteria": CRIT, "options": OPTS, "scores": SCORE, "weighted": dict(zip(OPTS, base)),
       "winner": OPTS[base.index(max(base))], "lead": round(sorted(base)[-1] - sorted(base)[-2], 3)}
oat = []
for c in W:
    for f in (0.8, 1.2):
        w = dict(W); w[c] = W[c] * f
        t = total(w); oat.append({"criterion": c, "factor": f, "winner": OPTS[t.index(max(t))],
                                  "margin_to_second": round(sorted(t)[-1] - sorted(t)[-2], 3)})
out["oat"] = oat
out["oat_winner_changes"] = sum(1 for o in oat if o["winner"] != out["winner"])
out["oat_min_margin"] = min(o["margin_to_second"] for o in oat)
rng = random.Random(7); wins = {o: 0 for o in OPTS}; N = 20000
for _ in range(N):
    g = [rng.gammavariate(1, 1) for _ in W]
    w = dict(zip(W, g)); t = total(w); wins[OPTS[t.index(max(t))]] += 1
out["dirichlet_win_fraction"] = {k: round(v / N, 3) for k, v in wins.items()}
# check: scores unchanged when all weights equal (limiting case) -> plain mean
eq = total({c: 1 for c in W})
out["equal_weights"] = dict(zip(OPTS, eq))
out["check_equal_weights_is_mean"] = all(abs(eq[i] - sum(SCORE[c][i] for c in W) / len(W)) < 1e-3 for i in range(4))
(HERE / "ch04_platform_trade.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    if k not in ("oat", "scores"): print(k, v)
