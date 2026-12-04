#!/usr/bin/env python3
"""Fig 12.3 -- focus shift vs imager bulk temperature for three barrel materials (ch12_defocus.json)."""
import json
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
d = json.load(open(ANA / "ch12_defocus.json"))
T = np.linspace(0, 50, 101)
t0 = d["D3_focus_set_C"]; rem = d["D1_thermal_remainder_um"]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.axhspan(-rem, rem, color="#e8eef5", lw=0)
ax.axvspan(*d["D3_imager_range_C"], color="#fdf0e6", lw=0, alpha=0.8)
for (m, v), c in zip(d["D2"].items(), [ORANGE, BLUE, GREEN]):
    ax.plot(T, v["defocus_um_per_K"] * (T - t0), color=c, lw=1.6, label=f"{m} ({v['defocus_um_per_K']:+.3f} µm/K)")
ax.text(1, rem + 0.8, f"thermal allocation ±{rem:.2f} µm (443 nm)", fontsize=8, color=BLUE)
ax.text(d["D3_imager_range_C"][0] + 0.5, -27, "predicted imager range (S2)", fontsize=8, color=ORANGE)
ax.set_xlabel("Imager bulk temperature (°C)"); ax.set_ylabel("Focus shift at detector (µm)")
ax.set_ylim(-30, 30); ax.set_xlim(0, 50)
ax.legend(loc="upper left", fontsize=7.5, bbox_to_anchor=(0.0, 0.93))
ax.set_title(f"Lens focal coefficient κ = {d['D2_kappa_ppm_per_K']:g} ppm/K (assumed); focus set at {t0:.1f} °C", fontsize=9)
save(fig, "fig_P1_12_3_defocus_T")
