#!/usr/bin/env python3
"""Figure 7.3 -- first-month survival against hours of system functional test."""
import contextlib, importlib.util, io, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

VOL = Path(__file__).resolve().parents[2]
OUT = VOL / "figures" / "out"
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, BAND = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e", "#e8eef5"
_fams = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
                     "axes.facecolor": "white", "savefig.facecolor": "white"})


def load(name):
    spec = importlib.util.spec_from_file_location(name, VOL / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [str(spec.origin)]
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    sys.argv = argv
    return mod


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
import numpy as np
m = load("ch07_life_test")
h = np.linspace(0, 6000, 200)
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for k, col in ((1.0, BLUE), (0.5, ORANGE), (0.25, GREEN)):
    ax.plot(h, [m.r_month(x, k) for x in h], color=col, label=f"test effectiveness k = {k}")
ax.axhline(0.90, color=GREY, ls=":", lw=0.8)
ax.set_xlabel("Hours of powered system test before launch"); ax.set_ylabel("P(survive first 30 days in orbit)")
ax.set_ylim(0.65, 1.0); ax.legend(frameon=False, fontsize=7.5, loc="lower right"); ax.grid(color="#eeeeee", lw=0.5)
save(fig, "fig_d4_07_3_test_hours")
