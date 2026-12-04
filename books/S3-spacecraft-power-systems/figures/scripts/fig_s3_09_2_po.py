#!/usr/bin/env python3
"""Figure 9.2 -- (a) P-V curves of the EOSAT-1 channel unit as the wing warms
after eclipse exit, with the first two minutes of the P&O trajectory;
(b) one string with four cells shaded to 30 %: two maxima, P&O stuck on
the local one. Data: ch09_pv_curves.json, ch09_po_traj.json,
ch09_shaded_pv.json (ch09_mppt_sim.py)."""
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
cur = json.loads((AN / "ch09_pv_curves.json").read_text())
tr = np.array(json.loads((AN / "ch09_po_traj.json").read_text()))
sh = json.loads((AN / "ch09_shaded_pv.json").read_text())
import math
# a tracked wing string sees cos(beta) through the arc (as ch09_mppt_sim)
g0 = math.cos(math.radians(-30.66))
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.4))
for k, (T, c) in enumerate(cur.items()):
    ax[0].plot(c["v"], np.array(c["p"]) * g0, color=C[k], lw=1.2, label=f"{float(T):.0f} \u00b0C")
ax[0].plot(tr[:10, 1], tr[:10, 2], "-o", ms=2.5, lw=0.6, color="k", label="P&O, 0\u201318 s (penumbra)")
ax[0].plot(tr[10:, 1], tr[10:, 2], "o", ms=2.5, color=C[5], label="P&O, 20\u2013120 s")
for k in (2, 5, 8):
    ax[0].annotate(f"{tr[k,0]:.0f} s", (tr[k, 1], tr[k, 2]), xytext=(4, -10), textcoords="offset points", fontsize=7)
ax[0].set_xlabel("String voltage (V)"); ax[0].set_ylabel("Power (W)")
ax[0].set_title("(a) Wing string at eclipse exit, EOL, 0.3 V steps", loc="left"); ax[0].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
ax[0].set_xlim(20, 62); ax[0].set_ylim(0, 24)
v = np.array(sh["v"]); ax[1].plot(v, sh["p_unshaded"], color=C[6], lw=1, ls="--", label="unshaded")
ax[1].plot(v, sh["p"], color=C[0], lw=1.4, label="4 of 18 cells at 30 %")
for (vm, pm) in sh["maxima"]:
    ax[1].plot(vm, pm, "o", color=C[1], ms=4)
ax[1].annotate("global maximum", sh["maxima"][0], xytext=(12, 12.5), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
ax[1].annotate("P&O settles here", (sh["po_settle_v"], sh["po_settle_p"]), xytext=(30, 10.5), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
ax[1].set_xlabel("String voltage (V)"); ax[1].set_title("(b) Partial shading, 65 °C BOL", loc="left")
ax[1].legend(fontsize=7.5, loc="upper left"); ax[1].set_ylim(0, 22)
fig.tight_layout(); save(fig, "fig_s3_09_2_po")
