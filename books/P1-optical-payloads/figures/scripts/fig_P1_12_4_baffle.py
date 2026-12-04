#!/usr/bin/env python3
"""Fig 12.4 -- external baffle geometry and required length vs Sun exclusion angle (ch12_baffle.json)."""
import json, math
import numpy as np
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
d = json.load(open(ANA / "ch12_baffle.json"))
hf = math.radians(d["half_fov_deg"]); Df = d["D_front_mm"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.4), gridspec_kw={"width_ratios": [1, 1.25]})
L = d["B3"]["45"]["L_mm"]; rf = Df / 2; ra = rf + L * math.tan(hf)
a1.plot([-rf, rf], [0, 0], color=BLUE, lw=3)
a1.plot([-rf, -ra], [0, L], color=INK, lw=1.2); a1.plot([rf, ra], [0, L], color=INK, lw=1.2)
a1.plot([-ra, -ra - 6], [L, L], color=INK, lw=1.2); a1.plot([ra, ra + 6], [L, L], color=INK, lw=1.2)
ts = math.radians(45)
for x in np.linspace(-ra, ra, 7):
    a1.plot([x + 18 * math.tan(ts), x], [L + 18, L], color=ORANGE, lw=0.7)
a1.plot([ra + 18 * math.tan(ts), ra - L * math.tan(ts)], [L + 18, 0], color=ORANGE, lw=1.0, ls="--")
a1.plot([0, -ra], [0, L], color=GREY, lw=0.7, ls=":"); a1.plot([0, ra], [0, L], color=GREY, lw=0.7, ls=":")
a1.text(0, -7, f"front element  Ø {Df:.1f} mm", ha="center", fontsize=7.5, color=BLUE)
a1.text(-ra - 4, L / 2, f"L = {L:.0f} mm", ha="right", fontsize=7.5)
a1.text(ra + 2, L + 14, "Sun at 45°", fontsize=7.5, color=ORANGE)
a1.set_aspect("equal"); a1.axis("off"); a1.set_title("Straight baffle, 45° exclusion", fontsize=9)
th = np.linspace(20, 80, 300)
Lr = Df / (np.tan(np.radians(th)) - np.tan(hf))
a2.plot(th, Lr, color=BLUE, lw=1.6)
a2.axhline(d["envelope_length_mm"], color=GREY, ls="--", lw=1)
a2.text(21, d["envelope_length_mm"] + 4, "whole instrument envelope 176.5 mm", fontsize=7.5, color=GREY)
a2.axvline(d["earth_disc_radius_deg"], color=GREEN, lw=1)
a2.text(d["earth_disc_radius_deg"] + 0.8, 120, f"Earth limb\n{d['earth_disc_radius_deg']:.1f}°", fontsize=7.5, color=GREEN)
for k, v in d["B3"].items():
    a2.plot(float(k), v["L_mm"], "o", color=ORANGE, ms=4)
    a2.text(float(k) + 1, v["L_mm"] + 5, f"{v['L_mm']:.0f}", fontsize=7.5, color=ORANGE)
a2.set_ylim(0, 220); a2.set_xlim(20, 80)
a2.set_xlabel("Sun exclusion angle from boresight (deg)"); a2.set_ylabel("Baffle length L (mm)")
save(fig, "fig_P1_12_4_baffle")
