"""Figure style for S6 Chapters 12-14 and the appendices: white background, Montserrat when a
static face is installed (DejaVu Sans otherwise), Okabe-Ito colours, no chart junk, PNG 200 dpi."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
OUT.mkdir(exist_ok=True)
ANALYSIS = HERE.parents[1] / "analysis"
C = {"ink": "#1f1f1f", "blue": "#0072B2", "orange": "#E69F00", "green": "#009E73",
     "red": "#D55E00", "purple": "#CC79A7", "sky": "#56B4E9", "yellow": "#F0E442",
     "grey": "#7a7a7a", "light": "#d9d9d9", "band": "#eef3f8"}


def apply():
    fams = {f.name for f in font_manager.fontManager.ttflist if f.weight == 400 and "[wght]" not in f.fname}
    plt.rcParams.update({
        "font.family": "Montserrat" if "Montserrat" in fams else "DejaVu Sans",
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"], "text.color": C["ink"],
        "xtick.color": C["ink"], "ytick.color": C["ink"],
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "legend.frameon": False, "axes.grid": False, "mathtext.fontset": "dejavusans"})


def box(ax, x, y, w, h, text, fc="white", ec=None, fs=8, bold=False, r=0.02):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec or C["ink"], lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x0, y0, x1, y1, color=None, lw=1.0, style="-|>"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle=style, color=color or C["ink"], lw=lw, shrinkA=0, shrinkB=0))


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", p)
