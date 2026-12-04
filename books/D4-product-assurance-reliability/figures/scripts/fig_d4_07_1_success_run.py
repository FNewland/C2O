#!/usr/bin/env python3
"""Figure 7.1 -- success-run sample size against reliability and confidence."""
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
R = np.linspace(0.80, 0.995, 200)
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for C, col in ((0.60, GREEN), (0.90, BLUE), (0.95, ORANGE)):
    ax.semilogy(R, np.log(1 - C) / np.log(R), color=col, label=f"confidence {C:.0%}")
ax.plot([0.98], [np.log(0.1) / np.log(0.98)], "o", color=BLUE)
ax.annotate("patch release R = 0.98\nat 90 %: 114 trials", (0.98, 114), (0.90, 300), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
ax.set_xlabel("Reliability to demonstrate"); ax.set_ylabel("Trials with no failure")
ax.legend(frameon=False, fontsize=7.5); ax.grid(color="#eeeeee", lw=0.5)
save(fig, "fig_d4_07_1_success_run")
