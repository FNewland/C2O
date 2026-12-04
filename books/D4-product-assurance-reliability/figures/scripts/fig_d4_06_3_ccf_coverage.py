#!/usr/bin/env python3
"""Figure 6.3 -- command-link loss probability against beta and toggle coverage."""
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
m = load("ch06_fta")
betas = np.linspace(0, 0.10, 41)
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for c, col in ((1.0, BLUE), (0.95, ORANGE), (0.90, GREEN)):
    ax.plot(betas, [m.dynamic_exact(c_x=c, beta=b) * 1e3 for b in betas], color=col, label=f"toggle coverage c = {c:.2f}")
ax.axhline(m.hidden["both"] * 1e3, color=PURPLE, ls="--", lw=0.9)
ax.text(0.001, m.hidden["both"] * 1e3 * 0.93, "OBC and PDM switchover needing the lost command path (beta 0, c 1)", fontsize=6.8, color=PURPLE, va="top")
ax.set_yscale("log"); ax.set_xlabel("Common-cause fraction beta on the transponders")
ax.set_ylabel("P(command link lost by 3 y)  (x 10$^{-3}$)")
ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, 0.85))
from matplotlib.ticker import ScalarFormatter, NullFormatter
ax.yaxis.set_major_formatter(ScalarFormatter()); ax.yaxis.set_minor_formatter(NullFormatter()); ax.set_yticks([2, 5, 10, 20, 50])
save(fig, "fig_d4_06_3_ccf_coverage")
