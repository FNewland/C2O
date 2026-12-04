#!/usr/bin/env python3
"""Figure 11.1 -- criticality matrix of the EOSAT-1 EPS FMECA, before and
after the recommended changes. Data: ch11_fmeca.json (ch11_fmeca.py)."""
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
rows = json.loads((AN / "ch11_fmeca.json").read_text())
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.6), sharey=True)
for ax, (sk, pk, title) in zip(axs, (("S", "P", "(a) Baseline"), ("S2", "P2", "(b) With recommended changes"))):
    for s in range(1, 5):
        for p in range(1, 5):
            cn = s * p
            col = "#f6d5c0" if (cn >= 6 or s == 4) else "#e8eef5"
            ax.add_patch(plt.Rectangle((p - 0.5, s - 0.5), 1, 1, fc=col, ec="white", lw=1.5))
    cells = {}
    for r in rows:
        cells.setdefault((r[sk], r[pk]), []).append(r["id"])
    for (s, p), ids in cells.items():
        ax.text(p, s, "\n".join(ids), ha="center", va="center", fontsize=6.5)
    ax.set_xlim(0.5, 4.5); ax.set_ylim(0.5, 4.5); ax.set_xticks([1, 2, 3, 4]); ax.set_yticks([1, 2, 3, 4])
    ax.set_xlabel("Probability level"); ax.set_title(title, loc="left"); ax.grid(False)
axs[0].set_ylabel("Severity level")
axs[1].text(4.45, 0.6, "shaded: CN \u2265 6 or severity 4", ha="right", fontsize=7, color=C[6])
save(fig, "fig_s3_11_1_fmeca")
