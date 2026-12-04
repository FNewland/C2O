"""Shared figure style for V1 chapters 5-8 (white background, Montserrat/DejaVu Sans, no chart junk)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
OUT.mkdir(parents=True, exist_ok=True)
ANALYSIS = HERE.parents[1] / "analysis"
REPO = HERE.parents[3]
EOSAT1 = REPO / "sim" / "configs" / "eosat1"

INK = "#1f1f1f"; BLUE = "#1f4e79"; ORANGE = "#c55a11"; GREEN = "#2e7d32"
PURPLE = "#6a1b9a"; GOLD = "#b8860b"; TEAL = "#00838f"; GREY = "#6e6e6e"
LIGHT = "#bdbdbd"; BAND = "#e8eef5"; BAND2 = "#fdf0e6"; RED = "#b71c1c"


FONT_DIR = REPO / "design" / "docs" / "assets" / "fonts"


def apply():
    for f in ("Montserrat-Regular.ttf", "Montserrat-Bold.ttf", "Montserrat-Italic.ttf", "Montserrat-SemiBold.ttf"):
        fp = FONT_DIR / f
        if fp.exists():
            font_manager.fontManager.addfont(str(fp))
    names = {f.name for f in font_manager.fontManager.ttflist}
    fam = "Montserrat" if "Montserrat" in names else "DejaVu Sans"
    plt.rcParams.update({
        "font.family": fam, "font.size": 9, "axes.edgecolor": INK,
        "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white", "axes.grid": False,
    })


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", p)


def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=8, lw=1.0, weight="normal", color=INK):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            weight=weight, color=color, wrap=True)


def arrow(ax, x0, y0, x1, y1, color=INK, lw=1.0, style="-|>", ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle=style, color=color, lw=lw, linestyle=ls,
                                shrinkA=0, shrinkB=0))
