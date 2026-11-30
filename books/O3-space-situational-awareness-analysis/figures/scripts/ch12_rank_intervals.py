"""Ch12: league table of countries by assets-tier composite risk faced, with 5-95 % rank
intervals from Orrery's Monte Carlo sensitivity (orrery.risk.assets.groups.rank_intervals),
top 20 by rank. Aggregates from the author's live snapshot of 13 Nov 2026
(ch12_live_aggregates.json). Deterministic."""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch12_rank_intervals.pdf"
D = json.loads((HERE / "ch12_live_aggregates.json").read_text())
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
rows = sorted(D["league"], key=lambda r: r["rank"])[:20]
y = np.arange(len(rows))[::-1]
fig, ax = plt.subplots(figsize=(6.0, 4.4))
for yi, r in zip(y, rows):
    ax.plot([r["rank_lo"], r["rank_hi"]], [yi, yi], color="#0072B2", lw=2.5, solid_capstyle="round")
    ax.plot([r["rank"]], [yi], marker="D", ms=5, color="black")
ax.set_yticks(y)
ax.set_yticklabels([r["label"] for r in rows], fontsize=8.5)
ax.set_xlabel("Rank (1 = most at risk); bar = 5-95 % interval, diamond = published rank")
ax.set_xlim(0, 42)
ax.grid(True, axis="x", color="0.9", lw=0.5)
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)