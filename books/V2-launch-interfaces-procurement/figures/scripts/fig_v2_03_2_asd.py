#!/usr/bin/env python3
"""Fig 3.2 -- SpaceX rideshare random MPE [SXRPUG Table 4-6], MPE + 3 dB, GEVS workmanship
and the series protoflight envelope (tools/testlevels), log-log. Breakpoints re-tabulated, redrawn."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#1f1f1f", "axes.labelcolor": "#1f1f1f", "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "axes.grid": False})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "grey": "#6e6e6e", "lg": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
import sys, numpy as np
sys.path.insert(0, str(REPO / "tools" / "testlevels" / "src"))
from c2o_testlevels import PSD, random_level
mpe = PSD.from_points([(20, .01), (50, .015), (700, .015), (800, .03), (925, .03), (2000, .00644)])
mpe3 = PSD.from_points([(20, .02), (50, .03), (700, .03), (800, .06), (925, .06), (2000, .01288)])
wm = PSD.from_points([(20, .01), (80, .04), (500, .04), (2000, .01)])
env = random_level(mpe, "protoflight", "gevs")
f = np.logspace(np.log10(20), np.log10(2000), 800)
fig, ax = plt.subplots(figsize=(7.0, 4.2))
ax.fill_between(f, 1e-3, env.psd(f), color=C["band"], lw=0)
ax.loglog(f, env.psd(f), color=C["a1"], lw=2.4, label=f"Protoflight envelope (series baseline), {env.grms:.2f} grms")
ax.loglog(f, mpe3(f), color=C["a2"], lw=1.4, ls="--", label=f"MPE + 3 dB, {mpe3.grms():.2f} grms")
ax.loglog(f, wm(f), color=C["a3"], lw=1.4, ls="-.", label=f"GEVS workmanship, {wm.grms():.2f} grms")
ax.loglog(f, mpe(f), color=C["ink"], lw=1.4, label=f"SpaceX rideshare MPE, {mpe.grms():.2f} grms")
ax.annotate("workmanship short by 4.43 dB\nat 925 Hz", xy=(925, 0.0216), xytext=(260, 0.0065), fontsize=7.8,
            arrowprops=dict(arrowstyle="-|>", color=C["grey"], lw=0.8))
ax.set_xlim(20, 2000); ax.set_ylim(3e-3, 0.1)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Acceleration spectral density (g²/Hz)")
ax.legend(fontsize=7.6, frameon=False, loc="upper left")
save(fig, "fig_v2_03_2_asd")
