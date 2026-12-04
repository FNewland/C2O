#!/usr/bin/env python3
"""Figure 6.2 -- error of the rare-event approximation."""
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
q = np.logspace(-4, np.log10(0.3), 200)
fig, ax = plt.subplots(figsize=(6.0, 3.4))
for n, col in ((2, BLUE), (7, ORANGE), (18, GREEN)):
    ex = 1 - (1 - q) ** n
    ax.loglog(q, (n * q - ex) / ex, color=col, label=f"{n} disjoint cut sets of probability q")
ax.axhline(0.1, color=GREY, ls=":", lw=0.8); ax.text(1.2e-4, 0.115, "10 % overestimate", fontsize=7, color=GREY)
ax.set_xlabel("Cut-set probability q"); ax.set_ylabel("Relative overestimate of top-event probability")
ax.legend(frameon=False, fontsize=7.5); ax.set_xlim(1e-4, 0.3)
save(fig, "fig_d4_06_2_rare_event")
