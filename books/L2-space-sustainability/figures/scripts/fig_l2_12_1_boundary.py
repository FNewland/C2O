#!/usr/bin/env python3
"""Fig 12.1 -- the four LCA phases (ESALCAHB structure, ISO 14040 family) and the system
boundary of EOSAT-1's screening LCA: what is inside, what is allocated, what is excluded.
Diagram only, no data."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_l2_12_1_boundary.png"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8})
fig, ax = plt.subplots(figsize=(7.4, 4.0)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
def box(x, y, w, h, t, fc="white", ec="#1f4e79", ls="-", fs=7.2, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=fc, ec=ec, lw=1.1, ls=ls))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")
# four phases on top
for i, t in enumerate(["1 Goal and scope\nfunctional unit, boundary,\nallocation", "2 Inventory\nflows in and out\nper process",
                       "3 Impact assessment\nEF categories,\ncharacterisation", "4 Interpretation\nranges, sensitivity,\nlimits of the claim"]):
    box(0.2 + i * 2.45, 4.45, 2.2, 0.95, t, fc="#e8eef5")
    if i < 3:
        ax.annotate("", xy=(0.2 + (i + 1) * 2.45, 4.92), xytext=(2.4 + i * 2.45, 4.92),
                    arrowprops=dict(arrowstyle="->", color="#444"))
ax.annotate("", xy=(1.3, 4.42), xytext=(8.65, 4.42),
            arrowprops=dict(arrowstyle="->", color="#888", connectionstyle="arc3,rad=0.06", ls="--"))
ax.text(4.95, 4.22, "iterate: interpretation revises scope", ha="center", fontsize=6.8, color="#888")
# boundary
ax.add_patch(plt.Rectangle((0.2, 0.25), 9.6, 3.7, fill=False, ec="#c55a11", lw=1.4, ls="--"))
ax.text(0.35, 3.72, "System boundary: EOSAT-1 mission, functional unit = 2 years of ocean-colour imaging from 513 km SSO",
        fontsize=7.2, color="#c55a11", weight="bold")
stages = [("Manufacture\n(spacecraft, parts)\nnot quantified:\nno open inventory", "#bdbdbd", "--"),
          ("Launch\nFalcon 9 rideshare,\nmass-allocated share\n(Barker2024 EIs)", "#1f4e79", "-"),
          ("Operations\n5 ground stations,\ncontrol centre,\n2 years", "#1f4e79", "-"),
          ("Disposal and\nre-entry\nAl₂O₃, NO,\nsurviving mass", "#1f4e79", "-")]
for i, (t, ec, ls) in enumerate(stages):
    box(0.45 + i * 2.35, 1.75, 2.05, 1.55, t, ec=ec, ls=ls)
    if i < 3:
        ax.annotate("", xy=(0.45 + (i + 1) * 2.35, 2.52), xytext=(2.5 + i * 2.35, 2.52),
                    arrowprops=dict(arrowstyle="->", color="#444"))
box(0.45, 0.45, 4.4, 0.95, "Allocated, not owned: launcher hardware, upper-stage re-entry,\nshared ground stations (by contact time)", ec="#6e6e6e", ls="--")
box(5.15, 0.45, 4.4, 0.95, "Excluded: end-of-life of ground assets, staff travel,\nlaunch-site operations, propellant production", ec="#6e6e6e", ls=":")
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01); fig.savefig(OUT, dpi=200); print(OUT)
