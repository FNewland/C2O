#!/usr/bin/env python3
"""Figure 5.1 -- FMEA/FMECA process flow (after ECSS-Q-ST-30-02C, redrawn)."""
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
from matplotlib.patches import FancyBboxPatch
steps = ["Define product,\nfunctions, phases", "Build functional block\ndiagram and RBD", "List failure modes\nper item and phase",
         "Local and end effects;\nassign severity", "Detection and\ncompensation", "Probability level PN\nCN = SN x PN (FMECA)",
         "Critical items and\nsingle-point failures", "Recommendations,\nCIL, risk register, HSIA"]
fig, ax = plt.subplots(figsize=(7.2, 2.9)); ax.set_axis_off(); ax.set_xlim(0, 4); ax.set_ylim(0, 2)
for i, s in enumerate(steps):
    r, c = divmod(i, 4)
    x = c if r == 0 else 3 - c
    y = 1.35 if r == 0 else 0.25
    ax.add_patch(FancyBboxPatch((x + 0.06, y), 0.88, 0.5, boxstyle="round,pad=0.02", fc=BAND if i not in (5, 6) else "#fdf0e6", ec=BLUE, lw=1))
    ax.text(x + 0.5, y + 0.25, f"{i+1}. {s}", ha="center", va="center", fontsize=6.6, color=INK)
for i in range(7):
    r, c = divmod(i, 4)
    if i == 3:
        ax.annotate("", xy=(3.5, 0.78), xytext=(3.5, 1.33), arrowprops=dict(arrowstyle="->", color=INK))
    elif r == 0:
        ax.annotate("", xy=(c + 1.06, 1.6), xytext=(c + 0.94, 1.6), arrowprops=dict(arrowstyle="->", color=INK))
    else:
        x = 3 - (i - 4)
        ax.annotate("", xy=(x - 0.06, 0.5), xytext=(x + 0.06, 0.5), arrowprops=dict(arrowstyle="->", color=INK))
ax.annotate("", xy=(0.5, 1.33), xytext=(0.5, 0.78), arrowprops=dict(arrowstyle="->", color=GREY, ls="--"))
ax.text(0.56, 1.05, "design change:\nrepeat", fontsize=6.8, color=GREY, va="center")
save(fig, "fig_d4_05_1_fmeca_flow")
