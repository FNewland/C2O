#!/usr/bin/env python3
"""Figure 7.4 - margin history SRR to AR for mass, power and delta-V (data: ch07_results.json)."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = pathlib.Path(__file__).resolve().parent
VOL = HERE.parents[1]
ROOT = VOL.parents[1]
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for f in sorted((ROOT / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "axes.edgecolor": "#444444",
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "legend.frameon": False,
})
C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
     "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "brown": "#8d6e63"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

h = json.load(open(AN / "ch07_results.json"))["7D"]["hist"]
rv = [x["review"] for x in h]
fig, axs = plt.subplots(1, 3, figsize=(7.6, 2.6))
series = [("mass_margin", "Mass margin vs 12.00 kg (%)", C["orange"], [0, 0, 0, 0, 0]),
          ("power_margin", "EOL power margin (%)", C["blue"], [20, 15, 10, 5, 5]),
          ("dv_margin", "Delta-V margin, EOSAT-1 rule (m/s)", C["green"], [0, 0, 0, 0, 0])]
for ax, (k, lab, col, floor) in zip(axs, series):
    ax.plot(rv, [x[k] for x in h], marker="o", color=col, lw=1.8)
    ax.plot(rv, floor, color=C["grey"], ls="--", lw=.9)
    ax.set_title(lab, fontsize=8)
    ax.axhline(0, color=C["ink"], lw=.5)
    for i, x in enumerate(h):
        ax.text(i, x[k], f" {x[k]:.1f}", fontsize=6.5, va="bottom")
    ax.tick_params(labelsize=7)
fig.text(0.01, -0.02, "Dashed: required floor (mass >= 0 with system margin included; GSFC power ladder; delta-V >= 0).", fontsize=6.5, color=C["grey"])
fig.tight_layout()
save(fig, "fig_d2_07_4_history")
