#!/usr/bin/env python3
"""Figure 8.3 - EOSAT-1 TPMs by review against their planned profiles and alarm bands
(data: analysis/ch08_results.json)."""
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

d = json.load(open(AN / "ch08_results.json"))["8C"]
rv = [t["review"] for t in d["tpm"]]
x = range(len(rv))
fig, axs = plt.subplots(1, 4, figsize=(7.8, 2.5))
spec = [("power", "EOL power margin (%)", d["plan"]["power"], 1, C["blue"]),
        ("dv", "Delta-V margin (m/s)", d["plan"]["dv"], 1, C["green"]),
        ("link", "Link margin at 5 deg (dB)", d["plan"]["link"], 1, C["purple"]),
        ("gsd", "GSD at nadir (m)", d["plan"]["gsd"], -1, C["orange"])]
for ax, (k, lab, plan, sense, col) in zip(axs, spec):
    p = [plan[r] for r in rv]
    v = [t[k] for t in d["tpm"]]
    top = max(v + p) * 1.25
    if sense > 0:
        ax.fill_between(x, 0 if min(p) >= 0 else min(p), p, color=C["band2"], step=None)
        ax.plot(x, [d["alarm"][k][r] for r in rv], color=C["gold"], ls=":", lw=1.0)
    else:
        ax.fill_between(x, p, top, color=C["band2"])
        ax.plot(x, [d["alarm"][k][r] for r in rv], color=C["gold"], ls=":", lw=1.0)
    ax.plot(x, p, color=C["grey"], ls="--", lw=.9)
    ax.plot(x, v, marker="o", color=col, lw=1.6)
    ax.set_xticks(list(x)); ax.set_xticklabels(rv, fontsize=6.5)
    ax.set_title(lab, fontsize=7.5); ax.tick_params(labelsize=6.5)
    ax.set_ylim(0, top)
fig.text(0.01, -0.03, "Dashed: threshold of the planned profile; dotted: alarm (watch) level; shaded: non-compliant region.", fontsize=6.5, color=C["grey"])
fig.tight_layout()
save(fig, "fig_d2_08_3_tpm")
