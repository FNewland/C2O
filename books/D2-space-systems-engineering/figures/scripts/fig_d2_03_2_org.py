#!/usr/bin/env python3
"""Figure 3.2: the PM-SE-PA triangle in the EOSAT-1 project organisation: reporting lines,
the independent PA reporting route, and the boards each role sits on."""
import pathlib, sys
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
apply_style()
fig, ax = plt.subplots(figsize=(9.5, 6))
ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 7)
def box(x, y, t, c, w=2.3, h=0.8, tc="white"):
    ax.text(x, y, t, ha="center", va="center", fontsize=8.5, color=tc, wrap=True,
            bbox=dict(boxstyle="round,pad=0.45", fc=c, ec=c))
box(5, 6.4, "Higher management and customer\n(university, funding agency)", COLORS["grey"])
box(5, 4.9, "Project manager\ncost, schedule, contracts, decisions", COLORS["accent"])
box(2.0, 3.2, "System engineer\ntechnical baseline, budgets,\nrequirements, interfaces, verification", COLORS["accent_6"])
box(8.0, 3.2, "Product assurance manager\nquality, NCRs, parts, materials,\nsafety, dependability", COLORS["accent_2"])
for i, t in enumerate(["AOCS", "EPS", "OBDH/FSW", "TT&C", "Payload", "Structure\n& thermal", "Propulsion", "Operations"]):
    box(0.75 + i * 1.21, 1.0, t, COLORS["band"], tc=COLORS["ink"])
ar = dict(arrowstyle="-", color=COLORS["ink"], lw=1.2)
ax.annotate("", (5, 5.35), (5, 5.95), arrowprops=ar)
ax.annotate("", (2.0, 3.85), (5, 4.45), arrowprops=ar)
ax.annotate("", (8.0, 3.85), (5, 4.45), arrowprops=ar)
for i in range(8):
    ax.annotate("", (0.75 + i * 1.21, 1.45), (2.0, 2.5), arrowprops=dict(arrowstyle="-", color=COLORS["grey"], lw=0.7))
ax.plot([8.9, 8.9, 6.55], [3.75, 6.4, 6.4], color=COLORS["accent_2"], lw=1.4, ls="--")
ax.annotate("", (6.45, 6.4), (6.9, 6.4), arrowprops=dict(arrowstyle="->", color=COLORS["accent_2"], lw=1.4))
ax.text(9.05, 5.1, "unimpeded access\nto higher management\n(ECSS-Q-ST-10C 5.1.1.1b)", fontsize=7.5, color=COLORS["accent_2"], va="center")
ax.text(5, 2.95, "CCB: PM (chair), SE, PA\nMRB: PA (chair), SE, supplier\nreview board: independent of all three",
        ha="center", fontsize=7.5, color=COLORS["ink"], bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=COLORS["grey_light"]))
fig.savefig(VOL / "figures/out/fig_d2_03_2_org.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_03_2_org.png")
