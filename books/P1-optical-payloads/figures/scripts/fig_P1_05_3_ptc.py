"""Figure 5.3: photon-transfer curve of the EOSAT-1 model detector (synthetic data from the X-04 model, EMVA 1288 method).

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_05_3_ptc.png at 200 dpi."""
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


d = json.load(open(AN / "ch05_detector.json"))["D3"]
m = np.array(d["mean_dn"]) - d["mean_dn"][0]
v = np.array(d["var_dn"])
fit = np.array(d["fit_mask"])
fig, ax = plt.subplots(figsize=(5.6, 3.4))
ax.plot(m[1:], v[1:], "o", ms=3.2, color=GREY, label="synthetic pairs (difference variance)")
ax.plot(m[fit], v[fit], "o", ms=3.2, color="#1f4e79", label="fit range (0–70 % of saturation)")
mm = np.linspace(1, m.max(), 200)
ax.plot(mm, d["K_est"] * mm + v[0], color="#c55a11", lw=1.2,
        label=f"σ² = K·μ + σ²(dark): K = {d['K_est']:.4f} DN/e⁻")
ax.axhline(v[0], color=INK, lw=0.7, ls=":")
ax.text(3, v[0] * 0.78, "read-noise floor", fontsize=7.5)
i = d["sat_index"]
ax.axvline(m[i], color=INK, lw=0.7, ls="--")
ax.text(m[i] * 0.45, 5, "saturation", fontsize=7.5)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(3, 1000)
ax.set_xlabel("Mean signal above dark, μ(y) (DN)")
ax.set_ylabel("Temporal variance σ²(y) (DN²)")
ax.legend(fontsize=7.5, loc="upper left")
fig.tight_layout()
save(fig, "fig_P1_05_3_ptc.png")
