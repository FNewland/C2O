#!/usr/bin/env python3
"""Fig 13.3 -- synthetic TVAC focus-through-temperature result: best focus at the GEVS protoflight
plateaus for an athermalised (Invar-class) and an aluminium barrel, error bars from the through-focus
Monte Carlo (ch13_test_uncertainty U2), depth-of-focus band. Data synthetic, method from Ch. 12-13."""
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
d = json.load(open(ANA / "ch13_test_uncertainty.json")); dz = json.load(open(ANA / "ch12_defocus.json"))
g = d["U6"]["gevs"]; sig = d["U2"]["sigma_estimate_um"]
T = np.array([g["protoflight"][0], g["acceptance"][0], g["predicted"][0], dz["D3_focus_set_C"], g["predicted"][1], g["acceptance"][1], g["protoflight"][1]])
rng = np.random.default_rng(13)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
dof = dz["dof_um"]["443"]; rem = dz["D1_thermal_remainder_um"]
ax.axhspan(-dof, dof, color="#e8eef5", lw=0); ax.axhspan(-rem, rem, color="#d5e1ee", lw=0)
for (m, c, mk) in (("Invar 36", GREEN, "o"), ("aluminium 6061", ORANGE, "s")):
    rate = dz["D2"][m]["defocus_um_per_K"]
    y = rate * (T - dz["D3_focus_set_C"]) + rng.normal(0, sig, T.size)
    ax.errorbar(T, y, yerr=2 * sig, fmt=mk, color=c, ms=4, capsize=2, lw=0.9, label=f"{m} barrel (synthetic)")
ax.text(1, dof + 0.6, f"depth of focus ±{dof:.2f} µm (443 nm)", fontsize=7.5, color=BLUE)
ax.text(1, -rem + 0.6, f"thermal allocation ±{rem:.2f} µm", fontsize=7.5, color=BLUE)
ax.set_ylim(-45, 45); ax.set_xlabel("TVAC plateau temperature (°C)"); ax.set_ylabel("Measured best focus (µm)")
ax.legend(loc="upper left", fontsize=7.5)
save(fig, "fig_P1_13_3_tvac_focus")
