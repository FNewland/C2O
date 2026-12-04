"""Figure 7.3: ECSS-E-ST-60-10 error indices on a synthetic attitude-error history (illustrative).

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_07_3_error_indices.png at 200 dpi."""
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


m = json.load(open(AN / "ch07_mtf_budget.json"))["M7"]
t = np.array(m["t"]); e = np.array(m["err"])
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
axs[0].plot(t, e * 1e3, color=INK, lw=0.6)
axs[0].axhline(m["APE_deg"] * 1e3, color="#c55a11", ls="--", lw=0.9)
axs[0].text(0.3, m["APE_deg"] * 1e3 + 0.2, f"APE (99.73 %) = {m['APE_deg']*1e3:.1f} mdeg", fontsize=7.5, color="#c55a11")
axs[0].set_xlabel("Time (s)"); axs[0].set_ylabel("Pointing error (mdeg)")
axs[0].set_title("(a) 20 s of attitude error")
sel = (t > 5) & (t < 5.05)
axs[1].plot((t[sel] - 5) * 1e3, (e[sel] - e[sel].mean()) * math.pi / 180 * 1e6, ".-", color=INK, ms=2, lw=0.6)
axs[1].axvspan(0, 4.1, color="#e8eef5")
axs[1].text(0.2, 6.5, "one dwell\n4.1 ms", fontsize=7)
axs[1].set_xlabel("Time (ms)"); axs[1].set_ylabel("Error about window mean (µrad)")
axs[1].set_title(f"(b) RPE: {m['RPE_urad']:.1f} µrad (99.73 %) per dwell")
fig.tight_layout()
save(fig, "fig_P1_07_3_error_indices.png")
