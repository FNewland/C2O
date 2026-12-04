#!/usr/bin/env python3
"""Fig 13.2 -- MTF and focus bench: source, slanted edge at collimator focus, off-axis parabola
collimator, unit under test on a rotation stage, focal plane on a focus stage. Values from ch13_test_uncertainty.json."""
import json
from matplotlib.patches import FancyBboxPatch, Rectangle, Arc, Polygon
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

style()
d = json.load(open(ANA / "ch13_test_uncertainty.json"))
fig, ax = plt.subplots(figsize=(7.4, 3.2)); ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
ax.add_patch(Rectangle((0.3, 2.0), 0.8, 1.0, fc="#fdf0e6", ec=INK)); ax.text(0.7, 1.7, "lamp +\nfilter", ha="center", va="top", fontsize=7)
ax.add_patch(Rectangle((1.6, 2.1), 0.12, 0.8, fc=INK, ec=INK)); ax.text(1.66, 3.15, "slanted-edge\ntarget", ha="center", fontsize=7)
ax.plot([1.72, 6.0], [2.5, 4.2], color=ORANGE, lw=0.8); ax.plot([1.72, 6.0], [2.5, 0.8], color=ORANGE, lw=0.8)
ax.add_patch(Arc((7.6, 2.5), 3.4, 4.0, theta1=150, theta2=210, color=BLUE, lw=2.5))
ax.text(5.4, 4.45, "collimator (off-axis parabola)\nf_c = %.0f mm, D_c = 100 mm" % d["U3"]["f_collimator_mm_for_50um_slit"], fontsize=7, color=BLUE)
for y in (1.2, 2.5, 3.8):
    ax.plot([6.0, 9.0], [y, y], color=ORANGE, lw=0.8)
ax.add_patch(FancyBboxPatch((9.0, 1.9), 1.5, 1.2, boxstyle="round,pad=0.03", fc="#e8eef5", ec=INK))
ax.text(9.75, 2.5, "EOSAT-1\nlens\n(UUT)", ha="center", va="center", fontsize=7)
ax.add_patch(Rectangle((10.7, 2.0), 0.15, 1.0, fc=GREEN, ec=INK)); ax.text(10.8, 1.75, "FPA on\nfocus stage", ha="center", va="top", fontsize=7)
ax.add_patch(Arc((9.75, 1.6), 2.2, 0.6, theta1=200, theta2=340, color=GREY, lw=1.0))
ax.text(9.75, 1.0, "rotation stage: field angle 0…±14.9°", ha="center", fontsize=7, color=GREY)
ax.text(0.3, 0.3, "Collimator MTF at UUT Nyquist: %.3f (443 nm), %.3f (865 nm), with λ/20 rms" % (d["U3"]["443"]["mtf_with_lambda20_rms"], d["U3"]["865"]["mtf_with_lambda20_rms"]), fontsize=7.5)
save(fig, "fig_P1_13_2_mtf_bench")
