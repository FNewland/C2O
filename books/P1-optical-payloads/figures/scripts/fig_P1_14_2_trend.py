#!/usr/bin/env python3
"""Fig 14.2 -- simulated radiometric trend at 443 nm: monthly lunar ratios (1 % per view) and
RadCalNet match-ups (3 % per point, assumed) on an assumed 1 %/yr degradation, with the
least-squares fit and its 2-sigma band. Synthetic data; method of ch14_constraints C3."""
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
rng = np.random.default_rng(142)
yrs = 3.0; rate = -1.0
tl = np.arange(0, yrs, 1 / 12); tr = np.sort(rng.uniform(0, yrs, 14))
lun = 100 * (1 + rate / 100 * tl) + rng.normal(0, 1.0, tl.size)
rcn = 100 * (1 + rate / 100 * tr) + rng.normal(0, 3.0, tr.size)
p, cov = np.polyfit(tl, lun, 1, cov=True)
tt = np.linspace(0, yrs, 100)
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(tl, lun, "o", color=BLUE, ms=3.5, label="lunar view (1 % per view)")
ax.errorbar(tr, rcn, yerr=3.0, fmt="s", color=ORANGE, ms=3.5, capsize=2, lw=0.8, label="RadCalNet match-up (3 %, assumed)")
ax.plot(tt, np.polyval(p, tt), color=INK, lw=1.2, label=f"fit to lunar: {p[0]:+.2f} ± {2*np.sqrt(cov[0,0]):.2f} %/yr (2σ)")
ax.plot(tt, 100 * (1 + rate / 100 * tt), color=GREY, lw=0.9, ls="--", label="true (simulated) −1 %/yr")
ax.set_xlabel("Years since commissioning"); ax.set_ylabel("Response relative to launch (%)")
ax.set_ylim(90, 108); ax.legend(fontsize=7.5, loc="upper right")
save(fig, "fig_P1_14_2_trend")
