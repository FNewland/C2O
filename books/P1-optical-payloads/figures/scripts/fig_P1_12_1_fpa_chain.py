#!/usr/bin/env python3
"""Fig 12.1 -- EOSAT-1 focal-plane thermal chain, values from tcs.yaml and ch12_thermal_interface.json."""
import json
from matplotlib.patches import FancyBboxPatch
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
d = json.load(open(ANA / "ch12_thermal_interface.json"))
c = d["T4_chain"]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
def box(x, y, w, h, txt, fc="#e8eef5"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", fc=fc, ec=INK, lw=0.8))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=8)
def arrow(x0, y0, x1, y1, txt="", col=INK, dy=0.15):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.0))
    if txt and x0 == x1:
        ax.text(x0 + 0.1, (y0 + y1) / 2, txt, ha="left", va="center", fontsize=7, color=col)
    elif txt:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, txt, ha="center", va="bottom", fontsize=7, color=col)
box(0.2, 3.6, 2.2, 1.0, "-Z radiator panel\n(panel_mz, Z-93 white)")
box(0.2, 1.9, 2.2, 1.0, "Imager node (payload)\n1.1 kg, the FPA sink", fc="#fdf0e6")
box(0.2, 0.2, 2.2, 1.0, "Structure (frame)\ncooler heat rejection")
box(3.3, 0.2, 1.9, 1.0, "Cooler\n15 W input\n%.0f %% of Carnot" % (100 * d["inputs"]["carnot_fraction"]))
box(6.0, 3.6, 1.8, 1.0, "FPA bracket\n0x0408\n%+.1f °C" % c["bracket_0x0408_C"])
box(6.0, 1.9, 1.8, 1.0, "Cold finger\n0x0601\n%+.1f °C" % c["cold_finger_0x0601_C"])
box(6.0, 0.2, 1.8, 1.0, "Detector die\n0x0617\n%+.1f °C" % c["die_0x0617_C"])
arrow(1.3, 2.9, 1.3, 3.6, "1.5 W/K", dy=0.0)
arrow(1.3, 1.9, 1.3, 1.2, "0.02 W/K", dy=0.0)
arrow(2.4, 2.4, 6.0, 2.4, "parasitic leak UA·ΔT\nUA = C/τ = %.3f W/K" % d["inputs"]["UA_W_per_K"], col=ORANGE)
arrow(6.0, 0.7, 5.2, 0.7, "", col=BLUE)
ax.text(5.6, 0.45, "lifted", ha="center", va="top", fontsize=7, color=BLUE)
arrow(3.3, 0.7, 2.4, 0.7, "", col=BLUE)
ax.text(2.85, 0.45, "15 W", ha="center", va="top", fontsize=7, color=BLUE)
arrow(6.9, 3.6, 6.9, 2.9, "−0.5 K", dy=0.0)
arrow(6.9, 1.9, 6.9, 1.2, "+0.5 K (self-heating)", dy=0.0)
ax.text(8.1, 4.4, "Setpoint %.0f °C (−20…0 commandable)" % d["inputs"]["setpoint_C"], fontsize=7.5)
ax.text(8.1, 3.95, "Ready: %.0f … %.0f °C" % tuple(c["ready_band_C"]), fontsize=7.5)
ax.text(8.1, 3.5, "and ≤ %.0f °C" % c["imaging_max_C"], fontsize=7.5)
ax.text(8.1, 3.05, "Control ±%.1f K (3σ)" % c["control_3sigma_K"], fontsize=7.5)
ax.text(8.1, 2.6, "Uncooled ≤ %+.1f °C" % c["uncooled_max_C"], fontsize=7.5)
ax.text(8.1, 2.15, "Imaging load %.0f W" % d["inputs"]["imaging_load_W"], fontsize=7.5)
save(fig, "fig_P1_12_1_fpa_chain")
