#!/usr/bin/env python3
"""Figure 5.2 - SDMP/SDMR deliverables and related debris analyses against the review gates (ESSB-ST-U-007 Table 7-1; ESSB-HB-U-003 Sec. 4.3; ESA-TECQI-HO-2025-003724)."""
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
cols = ["PRR\n(MDR)", "SRR", "PDR", "CDR", "QAR/\nFAR", "FRR", "Mid-\nmission", "Before\nexten-\nsion", "End of\nmission", "Before\nre-entry"]
rows = [
    ("SDMP (Annex A)", {0: "R", 1: "A"}),
    ("SDMR (Annex B)", {2: "R", 3: "R", 4: "A", 5: "R", 7: "A", 8: "A", 9: "A"}),
    ("Compliance matrix", {i: "R" for i in range(6)} | {7: "A", 8: "A"}),
    ("Probabilistic lifetime", {0: "p", 1: "p", 2: "R", 3: "R", 4: "R", 7: "A", 8: "A"}),
    ("Probability of disposal", {1: "p", 2: "R", 3: "R", 4: "R", 6: "R", 7: "A", 8: "A"}),
    ("Casualty-risk budget", {0: "p", 1: "R", 2: "R", 3: "A", 9: "R"}),
    ("Passivation design", {1: "p", 2: "R", 3: "R", 4: "A", 8: "A"}),
]
sty = {"R": (C["band"], C["blue"], "review"), "A": (C["blue"], "white", "approval"),
       "p": ("#f3f3f3", C["grey"], "preliminary")}
fig, ax = plt.subplots(figsize=(7.6, 3.4))
for j, (name, cells) in enumerate(rows):
    y = len(rows) - 1 - j
    ax.text(-0.6, y, name, ha="right", va="center", fontsize=8.5)
    for i in range(len(cols)):
        k = cells.get(i)
        if k:
            fc, tc, _ = sty[k]
            ax.add_patch(plt.Rectangle((i - 0.42, y - 0.36), 0.84, 0.72, fc=fc, ec=C["blue"] if k != "p" else C["grey"], lw=0.8))
            ax.text(i, y, k, ha="center", va="center", fontsize=8, color=tc, fontweight="bold")
for i, c in enumerate(cols):
    ax.text(i, len(rows) - 0.3, c, ha="center", va="bottom", fontsize=6.8)
ax.axvline(5.5, color=C["lgrey"], lw=1, ls="--")
ax.text(2.5, -0.95, "Development (Phases 0 to D)", ha="center", fontsize=8, color=C["grey"])
ax.text(7.5, -0.95, "In flight (Phases E and F)", ha="center", fontsize=8, color=C["grey"])
ax.text(-0.6, -0.95, "A approval   R review   p preliminary", ha="right", fontsize=7.5, color=C["grey"])
ax.set_xlim(-3.7, len(cols) - 0.4); ax.set_ylim(-1.3, len(rows) + 0.6)
ax.axis("off")
save(fig, "fig_l2_5_2_sdmp_reviews")
