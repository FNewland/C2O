#!/usr/bin/env python3
"""Fig. 7.1 -- minimum nameplate battery energy for each EOSAT-1 sizing case against the 100 Wh BPX.
Data: analysis/out/ch07_battery_sizing.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch07_battery_sizing.json").read_text())
cases = [("A  eclipse, 35 % DoD limit", d["A_E_req_Wh"]["value"]),
         ("C  safe-mode eclipse, cold, 35 % DoD", d["C_E_req_Wh"]["value"]),
         ("B  cycle life, 3 years (NMC fit)", d["B_E_req_Wh"]["value"]),
         ("B' cycle life with 20 % fade at EOL", d["B_E_req_fade20_Wh"]["value"]),
         ("D  LEOP: 24 h tumbling at 11.5 W, to 50 % SoC", d["D_E_req_24h_detumble_Wh"]["value"])]
fig, ax = plt.subplots(figsize=(7.2, 3.2))
labels = [c[0] for c in cases]; vals = [c[1] for c in cases]
cols = ["#1f4e79", "#1f4e79", "#2e7d32", "#2e7d32", "#c55a11"]
ax.barh(labels, vals, color=cols)
for i, v in enumerate(vals):
    ax.text(v + 2, i, f"{v:.0f} Wh", va="center", fontsize=8)
ax.axvline(100, color="#1f1f1f", lw=1); ax.text(101, -0.62, "BPX 100 Wh", fontsize=7.5)
ax.axvline(87, color="#6e6e6e", lw=0.8, ls="--"); ax.text(86, -0.62, "87 Wh window", fontsize=7.5, ha="right", color="#6e6e6e")
ax.set_ylim(4.6, -0.9); ax.set_xlim(0, 175); ax.set_xlabel("Minimum nameplate energy (Wh)")
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_07_1_sizing.png", dpi=200, bbox_inches="tight")
