#!/usr/bin/env python3
"""Figure 8.1 -- hazard-control order of precedence (after the ECSS Q-40 training material)."""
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
steps = [("1", "Design selection", "eliminate or minimise: failure tolerance, minimum-risk design, SW criticality"),
         ("2", "Automatic safety devices", "protection circuits, interlocks, relief devices"),
         ("3", "Design to contain", "enclosures, containment of venting or fragments"),
         ("4", "Warning devices", "telemetry alarms, indicators, ground-support monitors"),
         ("5", "Escape and safe haven", "for crewed systems; on the ground, evacuation zones"),
         ("6", "Special procedures", "controlled operations, training, RBF and handling rules")]
fig, ax = plt.subplots(figsize=(6.6, 3.6)); ax.set_axis_off(); ax.set_xlim(0, 10); ax.set_ylim(0, 6.3)
for i, (n, t, d) in enumerate(steps):
    y = 5.6 - i * 0.95; w = 9.2 - i * 0.7
    ax.add_patch(FancyBboxPatch((0.2, y - 0.38), w, 0.76, boxstyle="round,pad=0.02", fc=BAND if i < 3 else "#fdf0e6", ec=BLUE, lw=0.8))
    ax.text(0.45, y, n, fontsize=10, color=BLUE, va="center", weight="bold")
    ax.text(0.9, y + 0.13, t, fontsize=8, va="center", weight="bold"); ax.text(0.9, y - 0.17, d, fontsize=6.4, va="center", color=INK)
ax.annotate("", xy=(9.75, 0.6), xytext=(9.75, 5.9), arrowprops=dict(arrowstyle="->", color=GREY))
ax.text(9.85, 3.2, "less preferred", rotation=90, fontsize=7, color=GREY, va="center")
save(fig, "fig_d4_08_1_precedence")
