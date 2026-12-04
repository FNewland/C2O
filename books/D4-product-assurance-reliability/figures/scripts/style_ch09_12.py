"""Shared plotting style for the D4 Chapter 9-12 figure scripts.

White background, Montserrat (bundled with the C2O design docs, SIL OFL) with DejaVu Sans
fallback, no chart junk. Every figure is written as PNG at 200 dpi to figures/out/.
"""
from __future__ import annotations
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ROOT = HERE.parents[3]                      # .../c2o
FONT_DIR = ROOT / "design" / "docs" / "assets" / "fonts"

INK = "#1f1f1f"
BLUE = "#1f4e79"
ORANGE = "#c55a11"
GREEN = "#2e7d32"
PURPLE = "#6a1b9a"
GOLD = "#b8860b"
TEAL = "#00838f"
GREY = "#6e6e6e"
LIGHT = "#bdbdbd"
BAND = "#e8eef5"
BAND2 = "#fdf0e6"


def apply() -> None:
    for f in sorted(FONT_DIR.glob("Montserrat-*.ttf")):
        fm.fontManager.addfont(str(f))
    mpl.rcParams.update({
        "font.family": ["Montserrat", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.5,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "xtick.color": INK,
        "ytick.color": INK,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })


def save(fig, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"wrote {p.relative_to(ROOT)}")
    return p
