#!/usr/bin/env python3
"""Figure 6.2 - EOSAT-1 change history against the reviews, with the delta-V and power margins
after each change (data: analysis/ch06_results.json, d2_extensions.yaml milestones)."""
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
st = json.load(open(AN / "ch06_results.json"))["states"]
dates = [dt.date.fromisoformat(s["date"]) for s in st]
end = D["AR"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.4, 4.6), sharex=True)
import matplotlib.transforms as mt
for ax, key, lab, col in ((a1, "dv_margin", "Delta-V margin (m/s)", C["blue"]),
                          (a2, "p_margin", "EOL power margin (% of capability)", C["orange"])):
    xs = dates + [end]
    ys = [min(s[key], 55.0) for s in st] + [min(st[-1][key], 55.0)]   # S6 (ECR-006) is off scale
    ax.step(xs, ys, where="post", color=col, lw=1.8)
    ax.set_ylabel(lab)
    ax.set_ylim(0, 55)
    for rv in ("SRR", "PDR", "CDR", "QR", "AR"):
        ax.axvline(D[rv], color=C["lgrey"], lw=.8, zorder=0)
    for x in dates[1:]:
        ax.axvline(x, color=C["grey"], lw=.6, ls=":", zorder=0)
tr = mt.blended_transform_factory(a1.transData, a1.transAxes)
for rv in ("SRR", "PDR", "CDR", "QR", "AR"):
    a1.text(D[rv], 1.02, rv, transform=tr, fontsize=7, ha="center", color=C["grey"])
labels = ["S0", "ECR-001 imager", "ECR-002 orbit", "ECR-003 OBC", "DCR-004 cooler", "ECR-005 disposal",
          "ECR-006 iodine"]
for k, (x, l) in enumerate(zip(dates[1:], labels[1:])):
    a1.text(x, 20 if k == 4 else (30 if k == 5 else 52 - 7 * (k % 3)), " " + l, fontsize=6.5, va="center")
if st[-1]["dv_margin"] > 55:
    a1.annotate(f"{st[-1]['dv_margin']:+.1f} m/s, off scale", (dates[-1], 55), (dates[-1], 42), fontsize=6.5,
                color=C["blue"], ha="left", arrowprops=dict(arrowstyle="->", color=C["blue"], lw=.8))
a2.axhline(15, color=C["grey"], ls="--", lw=.8)
a2.text(D["SRR"], 16, "GSFC Phase B threshold 15 %", fontsize=6.5, color=C["grey"])
save(fig, "fig_d2_06_2_change_timeline")
