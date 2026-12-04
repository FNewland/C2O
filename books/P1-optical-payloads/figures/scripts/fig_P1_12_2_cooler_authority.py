#!/usr/bin/env python3
"""Fig 12.2 -- cooler floor vs imager (sink) temperature, simulator law (tcs_basic), with the setpoint
and readiness limits; sinks from S2 Ch. 8 marked. Reuses ch12_thermal_interface.lift()."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ANA = HERE.parents[1] / "analysis"
INK, BLUE, ORANGE, GREEN, PURPLE, GREY = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e"
def style():
    from matplotlib import font_manager as fm
    for f in sorted((HERE.parents[3] / "design/docs/assets/fonts").glob("Montserrat-*.ttf")):
        fm.fontManager.addfont(str(f))
    plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
        "font.size": 9, "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK,
        "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "axes.grid": True, "grid.color": "#e0e0e0", "grid.linewidth": 0.6, "legend.frameon": False})
def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(ANA))
import ch12_thermal_interface as ti   # noqa: E402  (prints its JSON; harmless)

style()
s = np.linspace(-5, 45, 201)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(s, [x - ti.lift(x, 0.0) for x in s], color=BLUE, lw=1.6, label="floor, idle (cooler on)")
ax.plot(s, [x - ti.lift(x, ti.Q_IMG) for x in s], color=ORANGE, lw=1.6, label="floor, imaging (+2 W)")
ax.axhline(ti.SETPOINT, color=INK, lw=1, ls="--"); ax.text(-4, ti.SETPOINT + 0.6, "setpoint −15 °C", fontsize=7.5)
ax.axhline(-3, color=PURPLE, lw=1, ls=":"); ax.text(-4, -2.4, "imaging limit −3 °C", fontsize=7.5, color=PURPLE)
for lab, x in [("S2 nominal", 10.9), ("S2 cooler on", 16.5), ("S2 hot imaging", 37.9)]:
    y = x - ti.lift(x, ti.Q_IMG)
    ax.plot(x, y, "o", color=ORANGE, ms=4); ax.text(x + 1.2, y - 5.0, f"{lab}\n{y:+.1f} °C", fontsize=7)
ax.set_xlabel("Imager (sink) temperature (°C)"); ax.set_ylabel("Achievable FPA floor (°C)")
ax.set_xlim(-5, 45); ax.set_ylim(-35, 15); ax.legend(loc="upper left", fontsize=7.5)
save(fig, "fig_P1_12_2_cooler_authority")
