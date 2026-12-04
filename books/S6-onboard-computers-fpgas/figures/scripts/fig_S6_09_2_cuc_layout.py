"""Figure 9.2 - CUC P-field and EOSAT-1 4+2 T-field layout (CCSDS 301.0-B-4)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
ANA = VOL / "analysis"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.5,
                     "figure.facecolor": "white", "axes.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]

from matplotlib.patches import Rectangle
fig, ax = plt.subplots(figsize=(7.0, 2.9)); ax.axis("off"); ax.grid(False)
def box(x, y, w, h, txt, col, fs=8):
    ax.add_patch(Rectangle((x, y), w, h, fc=col, ec="#1f1f1f", lw=0.8))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs)
# P-field bits
ax.text(0, 3.35, "P-field (1 octet, implicit on EOSAT-1): 0x2E", fontsize=9, weight="bold")
labs = [("0", "ext."), ("010", "code ID\nagency epoch"), ("11", r"coarse" "\n" r"octets $-$1 = 3"), ("10", "fine\noctets = 2")]
widths = [1, 3, 2, 2]; x = 0
for (v, l), w in zip(labs, widths):
    box(x, 2.3, w, 0.8, v, "#e8eef5", 9); ax.text(x + w / 2, 1.95, l, ha="center", va="top", fontsize=7); x += w
ax.text(0, 0.95, "T-field (6 octets, PUS TM secondary header octets 3 to 8)", fontsize=9, weight="bold")
x = 0
for i in range(4):
    box(x, 0, 1.6, 0.7, f"coarse {i}", "#fdf0e6"); x += 1.6
for i in range(2):
    box(x, 0, 1.6, 0.7, f"fine {i}", "#eaf4ea"); x += 1.6
ax.text(3.2, -0.35, r"whole seconds since J2000 (uint32, big-endian): 1 s to $2^{32}$ s = 136.1 yr", ha="center", fontsize=7)
ax.text(8.0, -0.35, r"$2^{-16}$ s = 15.26 $\mu$s", ha="center", fontsize=7)
ax.set_xlim(-0.2, 9.8); ax.set_ylim(-0.6, 3.6)
fig.savefig(OUT / "fig_S6_09_2_cuc_layout.png", dpi=200, bbox_inches="tight", pad_inches=0.08)
