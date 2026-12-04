#!/usr/bin/env python3
"""Figure 5.1 - verification flow from a debris requirement to closed evidence, with the EOSAT-1 lifetime requirement as the worked path."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import math
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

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
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "red": "#b71c1c"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")


def jload(name):
    return json.load(open(AN / name, encoding="utf-8"))


def box(ax, x, y, w, h, text, fc="#e8eef5", ec="#1f4e79", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color="#1f1f1f", wrap=True)


def arrow(ax, x0, y0, x1, y1, color="#444444"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=0, shrinkB=0))
fig, ax = plt.subplots(figsize=(7.2, 3.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 4.2); ax.axis("off")
steps = [("Requirement\n(clause, value,\nwhen applicable)", "ESSB-ST-U-007\n5.4.2.3 a.1:\nlifetime < 5 yr\nfrom end of life"),
         ("Verification\nmethod\nA / ROD / T / I", "Analysis (A):\n11 start epochs\nx 2 density\nmodels"),
         ("Evidence\n(analysis or\ntest report)", "p50 = 1.63 yr\np90 = 3.49 yr\n(ch05 script)"),
         ("Status in the\ncompliance\nmatrix", "C (compliant),\nassumptions\nlisted"),
         ("Close-out event\nand SDMR\nissue", "CDR; re-run\nat end of\nmission")]
x = 0.1
for i, (top, bot) in enumerate(steps):
    box(ax, x, 2.35, 1.75, 1.45, top, fs=7.6, bold=True)
    box(ax, x, 0.35, 1.75, 1.6, bot, fc=C["band2"], ec=C["orange"], fs=7.4)
    arrow(ax, x + 0.875, 2.35, x + 0.875, 1.95, C["grey"])
    if i < len(steps) - 1:
        arrow(ax, x + 1.75, 3.07, x + 2.0, 3.07)
        arrow(ax, x + 1.75, 1.15, x + 2.0, 1.15, C["orange"])
    x += 2.0
ax.text(0.1, 4.0, "Generic flow", fontsize=8.5, color=C["blue"], fontweight="bold")
ax.text(0.1, 0.05, "EOSAT-1 path for the LEO clearance lifetime", fontsize=8.5, color=C["orange"], fontweight="bold")
save(fig, "fig_l2_5_1_vflow")
