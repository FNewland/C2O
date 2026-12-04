#!/usr/bin/env python3
"""Figure 11.4 -- each EOSAT-1 power protection and the O1 card that responds
to it or backs it up. Schematic; content from section 11.5 Table 11.6."""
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

from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(7.6, 4.4)); ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, 60)
prot = ["UV flag 28.4 V, payload shed", "Per-line shed 27.8 / 27.2 / 26.5 / 26.1 V", "EPS safe 27.7 V or SoC 15 %",
        "SoC stages 30 / 20 / 10 %", "String yield < 70 % (report)", "LCL trip, 50 ms",
        "Cell failure (no dedicated monitor)", "Panel current zero in sun", "SoC < 10 %, falling in sun"]
cards = ["CTG-001", "CTG-001", "CTG-005", "CTG-023", "CTG-009", "CTG-012", "CTG-013", "CTG-024", "EMG-002"]
cpos = {"CTG-001": 54, "CTG-023": 46, "CTG-005": 38, "CTG-009": 30, "CTG-012": 22, "CTG-013": 14, "CTG-024": 6, "EMG-002": 0.5}
for k, (p, c) in enumerate(zip(prot, cards)):
    y = 55 - k * 6.3
    ax.add_patch(FancyBboxPatch((1, y - 2), 44, 4, boxstyle="round,pad=0.3", fc="#e8eef5", ec=C[0], lw=0.8))
    ax.text(23, y, p, ha="center", va="center", fontsize=7)
    yc = cpos[c] + 1.5
    ax.annotate("", (70, yc), (45.5, y), arrowprops=dict(arrowstyle="->", lw=0.7, color=C[6]))
for c, y in cpos.items():
    ax.add_patch(FancyBboxPatch((70, y - 0.3), 16, 3.6, boxstyle="round,pad=0.3",
                 fc="#fdf0e6" if c.startswith("EMG") else "#ffffff", ec=C[1], lw=0.9))
    ax.text(78, y + 1.5, c, ha="center", va="center", fontsize=7.5)
ax.text(1, 59.5, "On-board protection", fontsize=8.5, weight="semibold"); ax.text(70, 59.5, "O1 card", fontsize=8.5, weight="semibold")
save(fig, "fig_s3_11_4_cards")
