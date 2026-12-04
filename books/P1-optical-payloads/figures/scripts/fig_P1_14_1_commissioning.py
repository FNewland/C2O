#!/usr/bin/env python3
"""Fig 14.1 -- payload commissioning sequence COM-009 -> COM-010 -> COM-012 -> COM-011 with the
active duration of each card (planning estimates, ch14_constraints.json C2) and its acceptance gate."""
import json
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
d = json.load(open(ANA / "ch14_constraints.json"))["C2"]["active_min"]
gates = ["line on, STANDBY held,\n+2–3 W, status word clear", "fpa_ready = 1 at −15 °C,\nmargin > 0, p-p < 1 K",
         "FINE < 0.05° (3σ), product\nstored, CRC OK, bands present", "cal_valid_mask = 0x0F,\ndark mean/std, linearity set"]
fig, ax = plt.subplots(figsize=(7.4, 3.0))
t = 0.0
cols = [BLUE, ORANGE, GREEN, PURPLE]
for i, ((k, v), g) in enumerate(zip(d.items(), gates)):
    ax.barh(0, v, left=t, color=cols[i], alpha=0.85, height=0.5)
    ax.text(t + v / 2, 0, k.split(" ")[0], ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax.text(t + v / 2, 0.42 if i % 2 == 0 else -0.42, f"{v} min", ha="center", va="center", fontsize=7.5)
    ax.text(t + v / 2, 1.05 if i % 2 == 0 else -1.05, g, ha="center", va="center", fontsize=7)
    t += v + 12
ax.set_ylim(-1.6, 1.6); ax.set_yticks([]); ax.set_xlabel("Active time, cumulative (min), with gaps for passes and site overpasses not to scale")
ax.spines["left"].set_visible(False); ax.grid(False)
save(fig, "fig_P1_14_1_commissioning")
