"""Shared drawing helpers for S6 figures of Chapters 1-4 (clean style, white background)."""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ANALYSIS = HERE.parents[1] / "analysis"
CFG = HERE.parents[3] / "sim" / "configs" / "eosat1"

INK = "#1f1f1f"
BLUE = "#1f4e79"
ORANGE = "#c55a11"
GREEN = "#2e7d32"
PURPLE = "#6a1b9a"
GOLD = "#b8860b"
TEAL = "#00838f"
GREY = "#6e6e6e"
LIGHT = "#e8eef5"
LIGHT2 = "#fdf0e6"
LIGHT3 = "#eaf4ea"
LIGHT4 = "#f2ebf7"


FONT_DIRS = [HERE.parents[3] / "design" / "docs" / "assets" / "fonts", Path.home() / ".fonts"]


def style():
    fam = "DejaVu Sans"
    for d in FONT_DIRS:
        for fn in ("Montserrat-Regular.ttf", "Montserrat-Bold.ttf", "Montserrat-SemiBold.ttf"):
            if (d / fn).exists():
                font_manager.fontManager.addfont(str(d / fn))
                fam = "Montserrat"
    # use the static Regular face, not the variable-weight file
    if fam == "Montserrat":
        mpl.rcParams["font.weight"] = "normal"
    mpl.rcParams.update({
        "font.family": fam, "font.size": 9, "axes.edgecolor": INK, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "axes.grid": False, "legend.frameon": False, "mathtext.fontset": "dejavusans",
    })


def box(ax, x, y, w, h, text, fc=LIGHT, ec=BLUE, fs=8.5, bold=False, lw=1.2, ls="-"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                       fc=fc, ec=ec, lw=lw, ls=ls)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal", wrap=True)
    return p


def arrow(ax, xy0, xy1, color=INK, lw=1.1, style="-|>", ls="-", text=None, fs=7.5, both=False, offset=(0, 0.12)):
    st = "<|-|>" if both else style
    a = FancyArrowPatch(xy0, xy1, arrowstyle=st, mutation_scale=9, color=color, lw=lw, ls=ls,
                        shrinkA=1, shrinkB=1)
    ax.add_patch(a)
    if text:
        ax.text((xy0[0] + xy1[0]) / 2 + offset[0], (xy0[1] + xy1[1]) / 2 + offset[1], text,
                ha="center", va="bottom", fontsize=fs, color=color)


def canvas(w=7.2, h=4.2, xlim=(0, 10), ylim=(0, 6)):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    return fig, ax


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print(f"wrote {OUT / (name + '.png')}")
