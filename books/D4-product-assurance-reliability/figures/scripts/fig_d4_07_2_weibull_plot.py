#!/usr/bin/env python3
"""Figure 7.2 -- Weibull probability plot of synthetic censored CubeSat lifetimes."""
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
import numpy as np, math
m = load("ch07_life_test")
fig, ax = plt.subplots(figsize=(6.0, 3.8))
ax.plot(m.xs, m.ys, "o", ms=3, color=GREY, mfc="none", label=f"failures ({m.n_fail}), Johnson-adjusted median ranks")
x = np.linspace(m.xs.min() - 0.3, m.xs.max() + 0.3, 50)
for (b, e), col, lab in (((m.b_mle, m.e_mle), BLUE, "MLE"), ((m.b_rr, m.e_rr), ORANGE, "rank regression"), ((m.BETA0, m.ETA0), INK, "seeded (GSFC fit)")):
    ax.plot(x, b * (x - math.log(e)), color=col, lw=1.2, ls="-" if col != INK else ":", label=f"{lab}: beta {b:.2f}, eta {e:.0f} d")
ticks = [1, 10, 100, 1000]
ax.set_xticks([math.log(t) for t in ticks], [str(t) for t in ticks])
pt = [0.01, 0.05, 0.2, 0.5, 0.632, 0.9, 0.99]
ax.set_yticks([math.log(-math.log(1 - p)) for p in pt], [f"{p:g}" for p in pt])
ax.set_xlabel("Time in orbit (days, log scale)"); ax.set_ylabel("Unreliability F(t)")
ax.legend(frameon=False, fontsize=7, loc="upper left"); ax.grid(color="#eeeeee", lw=0.5)
save(fig, "fig_d4_07_2_weibull_plot")
