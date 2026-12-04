"""House style for S1 figures: white background, Montserrat (DejaVu Sans fallback), no chart junk."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis" / "out"

# Montserrat is installed here only as a variable font, which matplotlib renders at its thinnest
# weight; DejaVu Sans (allowed by the drafting brief) is used so that figures render the same everywhere.
FONT = "DejaVu Sans"
plt.rcParams.update({
    "font.family": FONT, "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8, "xtick.color": "#333333", "ytick.color": "#333333",
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "legend.frameon": False, "mathtext.fontset": "dejavusans",
})
C = ["#1f4e79", "#c55a11", "#548235", "#7f6000", "#7030a0", "#2e75b6", "#a5a5a5", "#bf0000"]


def analysis(name: str) -> dict:
    with open(ANA / f"{name}.json", encoding="utf-8") as fh:
        return json.load(fh)


def save(fig, name: str) -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTDIR / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUTDIR / f"{name}.png")
