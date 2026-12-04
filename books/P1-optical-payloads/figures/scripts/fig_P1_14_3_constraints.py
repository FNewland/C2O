#!/usr/bin/env python3
"""Fig 14.3 -- imaging constraints against one 94.5 min orbit (ch14_constraints.json C1)."""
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
c = json.load(open(ANA / "ch14_constraints.json"))["C1"]
P = c["period_min"]
rows = [("orbit period", P, GREY), ("power: sustainable duty 77 %", 0.77 * P, BLUE),
        ("thermal: imaging per orbit", 30.0, ORANGE), ("max. continuous imaging", c["continuous_limit_min"], ORANGE),
        ("one imaging activity (booked)", c["activity_booked_s"] / 60, GREEN), ("cooler lead to readiness", c["cooler_lead_s"] / 60, PURPLE),
        ("one 2048-line capture", c["capture_s"] / 60, INK)]
fig, ax = plt.subplots(figsize=(6.6, 3.2))
for i, (lab, v, col) in enumerate(rows[::-1]):
    ax.barh(i, v, color=col, alpha=0.85, height=0.6)
    ax.text(v + 1, i, f"{v:.1f} min" if v >= 1 else f"{v*60:.1f} s", va="center", fontsize=7.5)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=8)
ax.set_xlabel("Minutes"); ax.set_xlim(0, 110); ax.grid(axis="y", visible=False)
ax.text(108, 0.2, f"also: Sun elevation ≥ {c['solar_elevation_min_deg']:.0f}°, |roll| ≤ {c['max_off_nadir_deg']:.1f}°,\nFINE_POINT < 0.05° (3σ), SoC ≥ 40 %, fpa_ready = 1", ha="right", fontsize=7, color=INK)
save(fig, "fig_P1_14_3_constraints")
