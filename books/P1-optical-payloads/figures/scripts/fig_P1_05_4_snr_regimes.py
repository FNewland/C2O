"""Figure 5.4: SNR against signal with the read-, shot- and saturation-limited regimes; EOSAT-1 bands at Ltyp.

P1 Optical Payloads. Run from anywhere; writes figures/out/fig_P1_05_4_snr_regimes.png at 200 dpi."""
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


d = json.load(open(AN / "ch05_detector.json"))["D2"]
S = np.logspace(0, np.log10(40000), 400)
rn, qn, dk = 25.0, d["qnoise_e"], d["dark_e"]
snr = S / np.sqrt(S + rn**2 + qn**2 + dk)
fig, ax = plt.subplots(figsize=(5.6, 3.4))
ax.loglog(S, snr, color=INK, lw=1.5, label="EOSAT-1 model (X-04)")
ax.loglog(S, np.sqrt(S), color=GREY, ls="--", lw=1, label="shot limit √S")
ax.loglog(S, S / rn, color=GREY, ls=":", lw=1, label="read limit S/σ_r")
ax.axvline(625, color="#bdbdbd", lw=0.8)
ax.text(700, 1.2, "S = σ_r² = 625 e⁻", fontsize=7, color=GREY)
ax.axvline(40000, color=INK, lw=0.8, ls="-.")
ax.text(20000, 1.2, "full well", fontsize=7)
for b, x in d["bands"].items():
    ax.plot(x["signal_e"], x["snr"], "o", color=BAND_COL[int(b)], ms=6)
    ax.annotate(f"{b} nm", (x["signal_e"], x["snr"]), xytext=(-30, 8), textcoords="offset points", fontsize=7.5, color=BAND_COL[int(b)])
ax.set_xlabel("Signal per pixel S (e⁻)")
ax.set_ylabel("SNR")
ax.set_ylim(0.8, 300)
ax.legend(fontsize=7.5, loc="upper left")
fig.tight_layout()
save(fig, "fig_P1_05_4_snr_regimes.png")
