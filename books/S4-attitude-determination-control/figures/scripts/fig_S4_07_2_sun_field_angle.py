#!/usr/bin/env python3
"""Figure 7.2: Angle between the Sun and geomagnetic-field directions along one EOSAT-1 day (minimum-|beta| season), with the simulator's TRIAD gate and eclipse marked (analysis/ch07_vector_methods.py)."""
import json
import math
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
sys.path.insert(0, str(ANA))
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]
mpl.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 10, "axes.labelsize": 10, "axes.edgecolor": "#1f1f1f",
    "axes.prop_cycle": mpl.cycler(color=C), "axes.grid": True,
    "grid.color": "#bdbdbd", "grid.linewidth": 0.5, "grid.alpha": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 9,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "savefig.dpi": 200, "lines.linewidth": 1.8,
})


def data(ch):
    p = ANA / "out" / f"ch{ch:02d}.json"
    if not p.exists():
        raise SystemExit(f"run analysis/ch{ch:02d}_*.py --json {p} first")
    return json.loads(p.read_text())


def save(fig, name):
    out = OUTDIR / f"{name}.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.12, dpi=200)
    plt.close(fig)
    print("wrote", out.name)

d = data(7)
t = np.array(d["we72_t"]) / 3600; sep = np.array(d["we72_sep"]); ecl = np.array(d["we72_ecl"])
fig, ax = plt.subplots(figsize=(7.5, 3.9))
s1 = sep.copy(); s1[ecl] = np.nan; s2 = sep.copy(); s2[~ecl] = np.nan
ax.plot(t, s1, color=C[0], lw=1.0, label="Sunlit (TRIAD available)")
ax.plot(t, s2, color=C[6], lw=0.8, alpha=0.6, label="Eclipse (no CSS)")
for y in (9.8, 170.2):
    ax.axhline(y, color=C[1], lw=1, ls="--")
ax.text(0.2, 13, "gate 9.8°", fontsize=8, color=C[1])
ax.set_xlim(0, 24); ax.set_ylim(0, 180); ax.set_yticks(range(0, 181, 30))
ax.set_xlabel("Time (h)"); ax.set_ylabel("Sun–field angle (°)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
save(fig, "fig_S4_07_2_sun_field_angle")
