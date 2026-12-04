"""Shared clean figure style for S1 Chapters 5-8 (white background, Montserrat/DejaVu Sans, no chart junk)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUTDIR = HERE.parent / "out"
ANALYSIS = HERE.parents[1] / "analysis"
# Register the static Montserrat files bundled with the design docs (the system variable font
# is read by matplotlib as Thin); fall back to DejaVu Sans if they are absent.
_FONT_DIR = HERE.parents[3] / "design" / "docs" / "assets" / "fonts"
for _f in sorted(_FONT_DIR.glob("Montserrat-*.ttf")):
    font_manager.fontManager.addfont(str(_f))
_fonts = {f.name for f in font_manager.fontManager.ttflist if "[wght]" not in f.fname}
FONT = "Montserrat" if any(_FONT_DIR.glob("Montserrat-Regular.ttf")) else "DejaVu Sans"
plt.rcParams.update({
    "font.family": FONT, "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8, "xtick.color": "#444444", "ytick.color": "#444444",
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "legend.frameon": False, "mathtext.fontset": "dejavusans",
})
# Okabe-Ito palette
C = dict(blue="#0072B2", orange="#E69F00", green="#009E73", red="#D55E00", purple="#CC79A7",
         sky="#56B4E9", yellow="#F0E442", grey="#777777", black="#222222")


def data(name: str) -> dict:
    with open(ANALYSIS / "out" / f"{name}.json", encoding="utf-8") as fh:
        return json.load(fh)


def save(fig, name: str) -> Path:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    p = OUTDIR / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)
    return p
