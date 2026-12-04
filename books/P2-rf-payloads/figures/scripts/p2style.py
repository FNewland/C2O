"""Shared figure style for P2 *RF Payloads* (chapters 1-4 scripts).

White background, Montserrat (bundled with the D1 textbook sources, SIL OFL)
with DejaVu Sans fallback for Greek and maths, Okabe-Ito-based palette as the
series style (design/docs/assets/figures/oer_style.py), no chart junk.
Every figure is written at 200 dpi to figures/out/.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
ANALYSIS = VOL / "analysis"
FONT_DIR = REPO / "design" / "docs" / "assets" / "fonts"
sys.path.insert(0, str(ANALYSIS))

COL = {
    "ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
    "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
    "grey_l": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6",
}


def apply():
    from matplotlib import font_manager as fm
    for f in sorted(FONT_DIR.glob("Montserrat-*.ttf")):
        fm.fontManager.addfont(str(f))
    mpl.rcParams.update({
        "font.family": ["Montserrat", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.5,
        "axes.edgecolor": COL["ink"],
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": "#e3e3e3",
        "grid.linewidth": 0.6,
        "xtick.color": COL["ink"],
        "ytick.color": COL["ink"],
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "lines.linewidth": 1.6,
    })


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.png"
    fig.savefig(path, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", path.relative_to(VOL))
    return path


def load_module(name):
    """Import an analysis script as a module (its numbers are computed on import)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, ANALYSIS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
