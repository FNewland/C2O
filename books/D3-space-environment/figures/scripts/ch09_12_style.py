"""Figure style for D3 chapters 9-12 (white background, Montserrat with DejaVu Sans
fallback, Okabe-Ito based palette, no chart junk). Mirrors the series style in
design/docs/assets/figures/oer_style.py without importing it (that module pulls
in the D1 i18n helper)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
OUT = VOL / "figures" / "out"
ANALYSIS = VOL / "analysis"
REPO = VOL.parents[1]
FONT_DIR = REPO / "design" / "docs" / "assets" / "fonts"

C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
     "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
     "grey_light": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
SERIES = [C["blue"], C["orange"], C["green"], C["purple"], C["gold"], C["teal"], C["grey"]]


def apply():
    from matplotlib import font_manager as fm
    for f in sorted(FONT_DIR.glob("Montserrat-*.ttf")):
        fm.fontManager.addfont(str(f))
    mpl.rcParams.update({
        "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
        "font.size": 10, "axes.labelsize": 10, "axes.titlesize": 11,
        "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"], "text.color": C["ink"],
        "xtick.color": C["ink"], "ytick.color": C["ink"],
        "axes.prop_cycle": mpl.cycler(color=SERIES), "axes.grid": True,
        "grid.color": C["grey_light"], "grid.linewidth": 0.5, "grid.alpha": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "legend.fontsize": 8.5, "figure.facecolor": "white", "savefig.facecolor": "white",
        "savefig.dpi": 200, "lines.linewidth": 1.8})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print("wrote", p)


def load_json(name):
    return json.loads((ANALYSIS / name).read_text(encoding="utf-8"))
