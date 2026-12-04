#!/usr/bin/env python3
"""Figure 5.2 - ICD lifecycle IID -> IRD -> ICD -> as-built against the EOSAT-1 reviews (X-07)."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = pathlib.Path(__file__).resolve().parent
VOL = HERE.parents[1]
ROOT = VOL.parents[1]
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for f in sorted((ROOT / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "axes.edgecolor": "#444444",
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "legend.frameon": False,
})
C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
     "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "brown": "#8d6e63"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

import datetime as dt
import yaml
ms = yaml.safe_load(open(AN / "d2_extensions.yaml"))["milestones"]
D = {k: (v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))) for k, v in ms.items()}
rows = [
    ("IID: interfaces identified, owners named", D["KO_phaseB"], D["SRR"], C["grey"]),
    ("IRD: requirements on each interface", D["SRR"], D["PDR"], C["teal"]),
    ("ICD issue 1: preliminary, TBDs listed", D["PDR"], D["CDR"], C["blue"]),
    ("ICD issue 2: baselined, no TBD", D["CDR"], D["AR"], C["green"]),
    ("IDD / as-built ICD: measured values", D["QR"], D["ORR"], C["orange"]),
    ("ICD under operations CM (Phase E)", D["ORR"], D["ELR"], C["purple"]),
]
fig, ax = plt.subplots(figsize=(7.4, 3.3))
for k, (lab, a, b, col) in enumerate(rows):
    y = len(rows) - k
    ax.barh(y, (b - a).days, left=a, height=.55, color=col, alpha=.85)
    ax.text(a, y + .42, lab, fontsize=7.5, va="bottom")
for rv in ("SRR", "PDR", "CDR", "QR", "AR", "ORR", "LRR", "ELR"):
    ax.axvline(D[rv], color=C["lgrey"], lw=.8, zorder=0)
    ax.text(D[rv], 0.25, rv, rotation=90, fontsize=7, ha="right", va="bottom", color=C["grey"])
ax.set_yticks([]); ax.set_ylim(0, len(rows) + 1)
ax.spines["left"].set_visible(False)
ax.set_xlabel("Date (EOSAT-1 schedule, X-07)")
save(fig, "fig_d2_05_2_icd_life")
