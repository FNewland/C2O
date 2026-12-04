#!/usr/bin/env python3
"""Fig 13.1 -- diffraction MTF at the detector Nyquist frequency against defocus, 443 and 865 nm,
numerical pupil overlap with defocus (ch13_test_uncertainty U1); depth of focus marked."""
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
d = json.load(open(ANA / "ch13_test_uncertainty.json"))["U1"]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for b, c in (("443", BLUE), ("865", ORANGE)):
    u = d[b]
    ax.plot(u["curve_dz_um"], u["curve_mtf"], color=c, lw=1.6, label=f"{b} nm")
    ax.axvline(u["dof_um"], color=c, lw=0.8, ls="--"); ax.axvline(-u["dof_um"], color=c, lw=0.8, ls="--")
    ax.text(u["dof_um"] + 0.3, 0.12 if b == "443" else 0.05, f"±{u['dof_um']:.2f} µm", fontsize=7, color=c)
ax.set_xlabel("Defocus at the detector (µm)"); ax.set_ylabel("Diffraction MTF at Nyquist")
ax.set_ylim(0, 1); ax.set_xlim(-20, 20); ax.legend(loc="lower center", fontsize=8)
save(fig, "fig_P1_13_1_through_focus")
