#!/usr/bin/env python3
"""Figure 12.4 -- EOSAT-1 power margins (GSFC definition, EOL, worst beta)
for each operating profile and the ECSS failure case, against the
GSFC-STD-1000I Table 1.06-1 thresholds by phase. Data: ch12_budget.json."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
AN = VOL / "analysis" / "out"
FIG = VOL / "figures" / "out"
FIG.mkdir(parents=True, exist_ok=True)
_FONTS = VOL.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in sorted(_FONTS.glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "figure.facecolor": "white",
    "axes.facecolor": "white", "legend.frameon": False, "savefig.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")

import numpy as np
d = json.loads((AN / "ch12_budget.json").read_text())
m = d["margins_EOL_worst_beta"]
labels = ["nominal", "three captures", "manoeuvre", "one string lost\n(nominal)"]
vals = [m["nominal"]["gsfc_margin"], m["nominal_imaging"]["gsfc_margin"], m["manoeuvre"]["gsfc_margin"], d["gsfc_margin_one_string_lost"]]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = np.arange(len(vals)); ax.bar(x, np.array(vals) * 100, color=[C[0]] * 3 + [C[1]], width=0.55)
for xi, v in zip(x, vals): ax.text(xi, v * 100 + 1, f"{v*100:.1f} %", ha="center", fontsize=7.5)
for ph, th in d["gsfc_thresholds"].items():
    ax.axhline(th * 100, color=C[6], lw=0.7, ls="--"); ax.text(3.45, th * 100 + 0.5, f"GSFC {ph}: > {th*100:.0f} %", fontsize=6.5, color=C[6], ha="right")
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7.5); ax.set_ylabel("Margin (available \u2212 load)/available (%)")
ax.set_ylim(0, 60); ax.grid(axis="x", visible=False)
save(fig, "fig_s3_12_4_margins")
