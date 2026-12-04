"""Figure 5.5: dark signal against FPA temperature with the readiness band, and the cooler input power the simulator's model needs.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_05_5_dark_vs_T.png at 200 dpi."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
P1 = HERE.parents[1]
OUT = P1 / "figures" / "out"
AN = P1 / "analysis"
OUT.mkdir(parents=True, exist_ok=True)
from matplotlib import font_manager as _fm
_FONTS = P1.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in ("Montserrat-Regular.ttf", "Montserrat-Bold.ttf", "Montserrat-Italic.ttf"):
    if (_FONTS / _f).exists():
        _fm.fontManager.addfont(str(_FONTS / _f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "axes.titlesize": 9.5,
                     "legend.frameon": False, "mathtext.default": "regular"})
BAND_COL = {443: "#1f4e79", 560: "#2e7d32", 665: "#c55a11", 865: "#6a1b9a"}
GREY = "#6e6e6e"
INK = "#1f1f1f"


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", OUT / name)
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
def box(ax, x, y, w, h, text, fc="#e8eef5", ec="#1f4e79", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal", wrap=True)
def arrow(ax, x0, y0, x1, y1, text=None, fs=7, color="#444444", rad=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, lw=1.0, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.02, text, ha="center", va="bottom", fontsize=fs, color="#444444")
def blank(figsize):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return fig, ax


d = json.load(open(AN / "ch05_detector.json"))["D4"]
T = np.linspace(-25, 20, 200)
rate = 200 * 2 ** ((T + 15) / d["Td_assumed"])
fig, ax = plt.subplots(figsize=(6.0, 3.4))
ax.semilogy(T, rate * 4.098e-3, color=INK, lw=1.5, label="dark signal per 4.098 ms dwell (T_d = 7 K)")
lo, hi = d["ready_band_c"]
ax.axvspan(lo, hi, color="#e8eef5")
ax.text(lo + 0.3, 30, "imaging-ready\nband at −15 °C", fontsize=7)
ax.axvline(d["imaging_max_c"], color=GREY, ls="--", lw=0.8)
ax.text(d["imaging_max_c"] + 0.3, 0.13, "imaging max −3 °C", fontsize=7, color=GREY)
ax.axhline(1.0, color="#bdbdbd", lw=0.8)
for k in ("setpoint", "uncooled"):
    c = d["cases"][k]
    ax.plot(c["T_c"], c["dark_e"], "o", color="#c55a11")
    ax.annotate(f"{c['dark_e']:.2f} e⁻", (c["T_c"], c["dark_e"]), xytext=(-40, 8), textcoords="offset points", fontsize=7.5)
ax.set_xlabel("FPA temperature (°C)")
ax.set_ylabel("Dark electrons per dwell")
ax.set_ylim(0.1, 100)
ax2 = ax.twinx()
pw = d["cooler"]["power_W"]
ax2.plot([float(k) for k in pw], list(pw.values()), "s-", color="#2e7d32", ms=4, lw=1)
ax2.axhline(15, color="#2e7d32", ls=":", lw=0.8)
ax2.text(-8.5, 15.4, "configured 15 W", fontsize=7, color="#2e7d32")
ax2.set_ylabel("Cooler input power needed (W)", color="#2e7d32")
ax2.set_ylim(0, 20)
ax2.spines["right"].set_visible(True)
ax.legend(fontsize=7.5, loc="upper left")
fig.tight_layout()
save(fig, "fig_P1_05_5_dark_vs_T.png")
