"""Shared figure style for L2 Chapters 1-4 (same palette and fonts as l2_fig_late_common.py): white background, Montserrat
(bundled SIL OFL font from design/docs/assets/fonts, DejaVu Sans fallback), Okabe-Ito based
palette as the series style, PNG at 200 dpi to figures/out/."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
OUT = VOL / "figures" / "out"
ANALYSIS = VOL / "analysis"
FONTS = VOL.parents[1] / "design" / "docs" / "assets" / "fonts"

COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32",
          "accent_4": "#6a1b9a", "accent_5": "#b8860b", "accent_6": "#00838f",
          "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5", "band_2": "#fdf0e6",
          "white": "#ffffff"}


def apply_style():
    fam = "DejaVu Sans"
    if FONTS.exists():
        for f in FONTS.glob("Montserrat-*.ttf"):
            font_manager.fontManager.addfont(str(f))
        fam = "Montserrat"
    plt.rcParams.update({
        "font.family": fam, "font.size": 9, "axes.edgecolor": COLORS["ink"],
        "axes.labelcolor": COLORS["ink"], "xtick.color": COLORS["ink"],
        "ytick.color": COLORS["ink"], "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "axes.grid": False, "legend.frameon": False, "mathtext.fontset": "dejavusans",
    })


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", p)
