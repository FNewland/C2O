#!/usr/bin/env python3
"""Figure 7.3 - EOSAT-1 passivation sequence: the autonomy that is disabled before each energy store is made safe (cards NOM-014, EOL-001, EOL-002)."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import math
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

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
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "red": "#b71c1c"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")


def jload(name):
    return json.load(open(AN / name, encoding="utf-8"))


def box(ax, x, y, w, h, text, fc="#e8eef5", ec="#1f4e79", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color="#1f1f1f", wrap=True)


def arrow(ax, x0, y0, x1, y1, color="#444444"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, shrinkA=0, shrinkB=0))
fig, ax = plt.subplots(figsize=(9.0, 3.6))
ax.set_xlim(0, 12.4); ax.set_ylim(0, 4.6); ax.axis("off")
top = [("NOM-014 St 8\nburn to\ndepletion\n(< 5 g)", C["band2"], C["orange"]),
       ("NOM-014 St 9\ndisarm; heater\noff; inhibit\nlatched; line off", C["band2"], C["orange"]),
       ("EOL-001 St 1\nschedule off\nand emptied;\nOBCPs\nstopped", C["band"], C["blue"]),
       ("EOL-001 St 2\nevent-actions\n4001, 4003 off;\nmonitoring\noff", C["band"], C["blue"]),
       ("EOL-001 St 3-4\npayload and\ncooler off;\nwheels to 0 rpm;\nAOCS off", C["band2"], C["orange"]),
       ("EOL-001 St 5\ncharge\nregulator off", C["band2"], C["orange"]),
       ("EOL-002\nS-band PA, TX\noff; beacon\noff last", "#efe6f5", C["purple"])]
x = 0.1
for i, (t, fc, ec) in enumerate(top):
    box(ax, x, 2.0, 1.6, 1.7, t, fc=fc, ec=ec, fs=6.6)
    if i < len(top) - 1:
        arrow(ax, x + 1.6, 2.85, x + 1.75, 2.85)
    x += 1.75
ax.text(0.1, 4.25, "Energy stores (orange), autonomy (blue), emissions (purple): autonomy goes before the loads it could switch back on", fontsize=7.8)
res = [(0.1, 1.85, "Residue: >= 19 g solid iodine, heater off"), (1.85, 1.35, "No pressurant; reservoir cold, orifice closes"),
       (7.1, 1.85, "Residue: wheels coast ~42 min if unpowered"), (8.85, 1.35, "Residue: battery connected, discharges in eclipse")]
for xx, yy, t in res:
    ax.text(xx, yy, t, fontsize=6.8, color=C["grey"], va="top")
ax.text(0.1, 0.45, "If propulsion is unusable (CTG-028), the chain starts at EOL-001 and the non-compliance is reported", fontsize=7.4, color=C["ink"])
save(fig, "fig_l2_7_3_sequence")
