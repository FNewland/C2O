"""Shared figure style for S3 chapters 1-4 (clean, white, Montserrat/DejaVu Sans).

Registers the series' bundled Montserrat fonts (design/docs/assets/fonts, SIL OFL)
and writes PNG at 200 dpi to figures/out/. Palette: Okabe-Ito based, greyscale-distinct.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
OUT = VOL / "figures" / "out"
ANALYSIS = VOL / "analysis"
REPO = VOL.parents[1]
FONT_DIR = REPO / "design" / "docs" / "assets" / "fonts"
sys.path.insert(0, str(ANALYSIS))

INK = "#1f1f1f"
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]
GREY_L = "#bdbdbd"
BAND = "#e8eef5"


def apply():
    for f in sorted(FONT_DIR.glob("Montserrat-*.ttf")):
        fm.fontManager.addfont(str(f))
    mpl.rcParams.update({
        "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
        "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "text.color": INK, "axes.prop_cycle": mpl.cycler(color=C), "axes.grid": True,
        "grid.color": GREY_L, "grid.linewidth": 0.5, "grid.alpha": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "legend.fontsize": 8.5, "figure.facecolor": "white", "savefig.facecolor": "white",
        "savefig.dpi": 200, "lines.linewidth": 1.8,
    })


def save(fig, name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print("wrote", p.relative_to(VOL))


def data(name: str) -> dict:
    return json.loads((ANALYSIS / "out" / name).read_text(encoding="utf-8"))
