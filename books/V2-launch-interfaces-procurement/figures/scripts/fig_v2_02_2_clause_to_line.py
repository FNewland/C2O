#!/usr/bin/env python3
"""Fig 2.2 -- from a guide clause to a compliance-matrix line (flow diagram), with the
EOSAT-1 7-day propulsion rule as the worked thread (values from configs, Chapter 2)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#1f1f1f", "axes.labelcolor": "#1f1f1f", "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "axes.grid": False})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "grey": "#6e6e6e", "lg": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
from matplotlib.patches import FancyBboxPatch
steps = [
    ("1  Guide clause", "Propulsive manoeuvres wait at least\nseven days after separation [SXRPUG 3.3.4]"),
    ("2  Spacecraft requirement", "EOSAT-1 shall not fire its thruster\nbefore T+168 h"),
    ("3  Design value checked", "prop.yaml interlocks.min_phase = 6;\nNOMINAL declared T+48 to 72 h"),
    ("4  Verification method", "I (software configuration) and A\n(timeline); T in the LEOP rehearsal"),
    ("5  Status and action", "Gap of 96 to 120 h: flight rule or\nlater phase gate (V2-DR-02)"),
]
fig, ax = plt.subplots(figsize=(6.4, 4.4)); ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
for i, (h, d) in enumerate(steps):
    y = 0.86 - i * 0.18
    col = C["a2"] if i == 4 else C["a1"]
    ax.add_patch(FancyBboxPatch((0.02, y - 0.065), 0.96, 0.13, boxstyle="round,pad=0.006", fc="white", ec=col, lw=1.2))
    ax.text(0.04, y, h, fontsize=8.4, weight="bold", va="center", color=col)
    ax.text(0.41, y, d, fontsize=7.8, va="center", color=C["ink"], linespacing=1.3)
    if i < 4:
        ax.annotate("", xy=(0.15, y - 0.115), xytext=(0.15, y - 0.068),
                    arrowprops=dict(arrowstyle="-|>", color=C["grey"], lw=1))
ax.text(0.02, 0.0, "One clause can produce several lines; each line names one value, one method and one owner.", fontsize=7.2, color=C["grey"])
save(fig, "fig_v2_02_2_clause_to_line")
