#!/usr/bin/env python3
"""Figure 3.3 -- weighted trade of the telescope form with +/-20 % weight sensitivity
(analysis/ch03_trade.json)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

r = json.load(open(VOL / "analysis" / "ch03_trade.json"))
tot = np.array([o["totals"] for o in r["one_at_a_time"]])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw={"width_ratios": [1.5, 1]})
S = np.array(r["scores"])
im = a1.imshow(S, cmap="Blues", vmin=0, vmax=6, aspect="auto")
a1.set_xticks(range(3))
a1.set_xticklabels(["R", "C", "T"])
a1.set_yticks(range(len(r["criteria"])))
a1.set_yticklabels([f"{c} ({w:.2f})" for c, w in zip(r["criteria"], r["weights"])], fontsize=8)
for i in range(S.shape[0]):
    for j in range(3):
        a1.text(j, i, f"{S[i, j]:.0f}", ha="center", va="center", fontsize=9)
a1.grid(False)
a1.set_title("Scores (1-5) and weights", fontsize=10)
cols = [cp.COLORS["accent"], cp.COLORS["accent_2"], cp.COLORS["accent_3"]]
for j, name in enumerate(r["candidates"]):
    a2.bar(j, r["totals"][j], color=cols[j], alpha=0.8)
    a2.plot([j, j], [tot[:, j].min(), tot[:, j].max()], color="k", lw=2)
    a2.text(j, r["totals"][j] + 0.12, f"{r['totals'][j]:.2f}", ha="center", fontsize=9)
a2.set_xticks(range(3))
a2.set_xticklabels(r["candidates"], fontsize=8.5)
a2.set_ylabel("Weighted score")
a2.set_ylim(0, 5)
a2.set_title("Totals; bars span one-at-a-time ±20 % weights", fontsize=10)
fig.tight_layout()
cp.save(fig, "fig_P1_03_3_trade_matrix", VOL / "figures" / "out")
