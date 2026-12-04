#!/usr/bin/env python3
"""Fig 4.1 -- CG box of CDS Rev 14.1 Table 2 (6U) and EXOpod Nova Table 2 (6U/6UXL), both
mapped to EOSAT-1 axes (+-20, +-45, +-70 mm), with EOSAT-1's wet and dry CG from S1 E-10."""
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
from matplotlib.patches import Rectangle
wet, dry = (0.0, -5.1, 0.4), (0.0, -5.3, -1.3)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.8))
for ax, (i, j, lab) in zip(axs, ((1, 0, ("Y (mm)", "X (mm)")), (1, 2, ("Y (mm)", "Z (mm)")))):
    box = (20, 45, 70)
    ax.add_patch(Rectangle((-box[i], -box[j]), 2 * box[i], 2 * box[j], fc=C["band"], ec=C["a1"], lw=1.5))
    ax.plot(wet[i], wet[j], "o", color=C["a2"], ms=6, label="wet CG (12.40 kg)")
    ax.plot(dry[i], dry[j], "s", color=C["a3"], ms=5, mfc="none", label="dry CG (12.0 kg)")
    ax.axhline(0, color=C["lg"], lw=0.6); ax.axvline(0, color=C["lg"], lw=0.6)
    ax.set_xlim(-60, 60); ax.set_ylim(-80, 80); ax.set_aspect("equal")
    ax.set_xlabel(lab[0]); ax.set_ylabel(lab[1])
axs[0].legend(fontsize=7.4, frameon=False, loc="lower left")
axs[0].set_title("Cross-section", fontsize=8.6, loc="left"); axs[1].set_title("Along the deployment axis", fontsize=8.6, loc="left")
fig.text(0.02, -0.07, "Blue box: CG limit, identical for CDS 6U and EXOpod 6U/6UXL once their axes are mapped to EOSAT-1's. Largest use: 11 % of the Y allowance.", fontsize=7, color=C["grey"])
save(fig, "fig_v2_04_1_cg_box")
