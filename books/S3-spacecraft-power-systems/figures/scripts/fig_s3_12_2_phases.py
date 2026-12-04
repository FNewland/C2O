#!/usr/bin/env python3
"""Figure 12.2 -- per-orbit energy balance by mission phase (charge
efficiency applied to the stored surplus). Data: ch12_phases.json."""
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
d = json.loads((AN / "ch12_phases.json").read_text())["rows"]
names = [r["phase"] for r in d]; v = [r["dE_Wh"] for r in d]
fig, ax = plt.subplots(figsize=(6.8, 3.8))
y = np.arange(len(d))[::-1]
ax.barh(y, v, color=[C[1] if x < 0 else C[0] for x in v])
for yi, x in zip(y, v):
    ax.text(x + (1 if x >= 0 else -1), yi, f"{x:+.1f}", va="center", ha="left" if x >= 0 else "right", fontsize=7)
ax.set_yticks(y); ax.set_yticklabels(names, fontsize=7.5); ax.axvline(0, color="k", lw=0.8)
ax.set_xlabel("Energy balance per orbit (Wh)"); ax.set_xlim(-15, 75); ax.grid(axis="y", visible=False)
save(fig, "fig_s3_12_2_phases")
