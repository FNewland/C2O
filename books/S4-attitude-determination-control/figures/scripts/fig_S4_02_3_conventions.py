#!/usr/bin/env python3
"""Fig 2.3: quaternion conventions and how to translate between them (smo_common.attitude, SOLA-2017)."""
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL / "analysis"))
OUT = VOL / "figures" / "out"
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "a5": "#b8860b", "a6": "#00838f", "grey": "#6e6e6e", "light": "#bdbdbd", "band": "#e8eef5"}
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"],
                     "xtick.color": C["ink"], "ytick.color": C["ink"],
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "legend.frameon": False,
                     "mathtext.fontset": "dejavusans"})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / name)

fig, ax = plt.subplots(figsize=(7.2, 3.3)); ax.axis("off")
cols = ["", "EOSAT-1 / simulator", "Hamilton, active", "JPL (Shuster)"]
rows = [["Component order", "[x, y, z, w] scalar last", "[w, x, y, z] scalar first", "[x, y, z, w] scalar last"],
        ["Product rule", "Hamilton: i j = k", "Hamilton: i j = k", "JPL: i j = −k"],
        ["What q does", "passive: maps ECI to body", "active: rotates vectors", "passive: ref. to body"],
        ["DCM", "C = R(q)ᵀ", "R(q)", "C(q)"],
        ["Composition", "C(p⊗q) = C(q) C(p)", "R(p⊗q) = R(p) R(q)", "C(p⊗q) = C(p) C(q)"],
        ["Kinematics", "q̇ = ½ q ⊗ [ω; 0]", "q̇ = ½ q ⊗ [0; ω]", "q̇ = ½ [ω; 0] ⊗ q"],
        ["Same attitude written as", "q", "[w, x, y, z] of q", "q (numbers identical)"]]
tb = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="left", colLoc="left")
tb.auto_set_font_size(False); tb.set_fontsize(7.3); tb.scale(1.0, 1.45)
tb.auto_set_column_width([0, 1, 2, 3])
for (i, j), cell in tb.get_celld().items():
    cell.set_edgecolor(C["light"]); cell.set_linewidth(0.5)
    if i == 0:
        cell.set_facecolor(C["band"]); cell.set_text_props(weight="bold")
    if j == 1 and i > 0:
        cell.set_facecolor("#fdf0e6")
save(fig, "fig_S4_02_3_conventions.png")

