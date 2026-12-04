#!/usr/bin/env python3
"""Fig 14.1 -- verification flow of an RF payload from requirement to close-out (schematic)."""
import p2style as S
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

S.apply()
fig, ax = plt.subplots(figsize=(7.6, 4.0))
ax.set_xlim(0, 12.4); ax.set_ylim(0.1, 6.5); ax.axis("off")

def box(x, y, w, h, txt, fc=S.COL["band"]):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1", fc=fc, ec=S.COL["ink"], lw=0.9))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=6.6)

def arr(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=0.8, color=S.COL["ink"]))

box(0.1, 2.9, 1.9, 1.3, "Interface and\nperformance\nrequirements\n(Table 1.5)", S.COL["band2"])
box(2.4, 2.9, 1.9, 1.3, "Verification\nmatrix: method\n(T/A/R/I), level,\nstage")
box(4.7, 2.9, 1.9, 1.3, "Verification\nplan and test\nspecifications")
arr(2.0, 3.55, 2.4, 3.55); arr(4.3, 3.55, 4.7, 3.55)
rows = [("Analysis and review of design:\ncoupling, IM products, FOV, thermal", 5.2),
        ("Unit (payload) bench tests:\nNF, PER curve, linearity, blocking", 3.75),
        ("Antenna tests: pattern,\nreturn loss, deployment", 2.3),
        ("Spacecraft tests: EMC self-\ncompatibility, TVAC with RF, vibration", 0.85)]
for t, y in rows:
    box(6.95, y, 3.15, 1.15, t)
    arr(6.6, 3.55, 7.0, y + 0.575)
    arr(10.1, y + 0.575, 10.4, 3.55)
box(10.4, 2.9, 1.95, 1.3, "Verification\ncontrol document:\nclose-out with\nevidence", "#eef6ee")
box(0.1, 0.55, 6.4, 1.1, "In-orbit verification and calibration (Chapter 15):\nsensitivity, noise floor and message rate against the ground baselines", "#f3eefa")
ax.plot([11.375, 11.375, 3.3], [2.9, 0.25, 0.25], color=S.COL["ink"], lw=0.8)
ax.annotate("", xy=(3.3, 0.55), xytext=(3.3, 0.25), arrowprops=dict(arrowstyle="->", lw=0.8, color=S.COL["ink"]))
fig.tight_layout()
S.save(fig, "fig_P2_14_1_verification_flow")
