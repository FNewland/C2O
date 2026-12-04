#!/usr/bin/env python3
"""Figure 10.2 -- protection characteristics on one plot: the configured
LCL (1.0 A, 50 ms, FPA cooler line), an illustrative fast fuse I-t curve
(I2t constant, [ASSUMPTION] 2 A rating), the line's normal current at 24 V,
and the inrush of a 220 uF input charged through the current-limited LCL.
Data: ch10_trips.json."""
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
d = json.loads((AN / "ch10_trips.json").read_text())
r = next(x for x in d["rows"] if x["line"] == "fpa_cooler")
fig, ax = plt.subplots(figsize=(6.4, 3.8))
t = np.logspace(-5, 2, 400)
# LCL: limits at the trip current; trips after 50 ms
ax.loglog([1e-5, 0.05], [r["trip_A"], r["trip_A"]], color=C[0], lw=1.8, label="LCL: limit at trip level, off after 50 ms")
ax.loglog([0.05, 0.05], [r["trip_A"], 200], color=C[0], lw=1.8)
# illustrative fuse: I^2 t = 0.5 A^2 s melting, never below 1.5 x rating
i_f = np.maximum(np.sqrt(0.5 / t), 3.0)
ax.loglog(t, i_f, color=C[1], lw=1.4, ls="--", label="fast fuse, 2 A (illustrative I\u00b2t = 0.5 A\u00b2s)")
ax.axhline(r["i_max_24V_A"], color=C[2], lw=1, ls=":", label=f"normal current {r['i_max_24V_A']:.2f} A at 24 V")
tin = r["t_inrush_ms"] / 1e3
ax.fill_between([1e-5, tin], 0.01, r["trip_A"], color=C[3], alpha=0.15, lw=0)
ax.text(1.2e-5, 0.35, f"inrush of 220 \u00b5F at the limit: {r['t_inrush_ms']:.1f} ms", fontsize=7.5, color=C[3])
ax.set_xlabel("Time (s)"); ax.set_ylabel("Current (A)"); ax.set_ylim(0.1, 200); ax.set_xlim(1e-5, 100)
ax.legend(fontsize=7.5, loc="upper right"); ax.grid(True, which="both", color="#eeeeee")
save(fig, "fig_s3_10_2_trip")
