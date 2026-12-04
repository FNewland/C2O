#!/usr/bin/env python3
"""Figure 14.3 - anechoic chamber geometry for the whole-spacecraft S-band pattern test (from ch14_chamber_size.json)."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8, "figure.facecolor": "white"})
d = json.loads((HERE.parents[1]/"analysis/ch14_chamber_size.json").read_text())
c = d["S-band patch on the whole 6U"]; r = c["r_required_m"]; L = c["chamber_length_m"]
fig, ax = plt.subplots(figsize=(7.0, 2.8))
ax.add_patch(Rectangle((0, 0), L, 2.2, fc="white", ec="black", lw=1.2))
for x in [i*0.2 for i in range(int(L/0.2)+1)]:
    ax.add_patch(Polygon([[x, 0], [x+0.1, 0.15], [x+0.2, 0]], fc="#bdbdbd", ec="none"))
    ax.add_patch(Polygon([[x, 2.2], [x+0.1, 2.05], [x+0.2, 2.2]], fc="#bdbdbd", ec="none"))
src = 1.0; aut = 1.0 + r
ax.add_patch(Polygon([[src-0.25, 0.95], [src, 1.1], [src-0.25, 1.25]], fc="#1f4e79"))
ax.text(src-0.15, 1.38, "source horn", ha="center", fontsize=7)
ax.add_patch(Rectangle((aut-0.05, 0.9), 0.1, 0.44, fc="#c55a11"))
ax.text(aut, 1.45, "6U on positioner\n(D = %.2f m)" % c["D_m"], ha="center", fontsize=7)
ax.add_patch(Circle((aut, 1.1), 0.3, fc="none", ec="#2e7d32", ls="--"))
ax.text(aut, 0.6, "quiet zone", ha="center", fontsize=7, color="#2e7d32")
ax.annotate("", (aut, 0.35), (src, 0.35), arrowprops=dict(arrowstyle="<->"))
ax.text((src+aut)/2, 0.42, "r = max(2D$^2$/$\\lambda$, 10$\\lambda$, 10D) = %.2f m at 2200 MHz" % r, ha="center", fontsize=7.5)
ax.annotate("", (L, -0.15), (0, -0.15), arrowprops=dict(arrowstyle="<->"), annotation_clip=False)
ax.text(L/2, -0.32, "inside length about %.1f m (r + 1 m behind each end)" % L, ha="center", fontsize=7.5)
ax.set_xlim(-0.2, L+0.2); ax.set_ylim(-0.5, 2.3); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_14_3_chamber.png", dpi=200, bbox_inches="tight")
