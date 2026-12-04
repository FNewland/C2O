#!/usr/bin/env python3
"""Figure 16.2: EOSAT-1 space-weather response timeline: alert sources, thresholds and the
actions of Table 16.4, laid out against time from the solar event. Schematic; times are the
order-of-magnitude transit times given in the chapter text."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL.parents[1] / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as P
import matplotlib.pyplot as plt

P.apply_style()
fig, ax = plt.subplots(figsize=(6.6, 3.6))
ax.set_xlim(-0.5, 10.5); ax.set_ylim(0, 4.2); ax.axis("off")
lanes = [(3.4, "Radio blackout (R)\nX-rays, 8 min", P.COLORS["accent_5"]),
         (2.3, "Radiation storm (S)\nprotons, 0.5-several h", P.COLORS["accent_2"]),
         (1.2, "Geomagnetic storm (G)\nCME, 1-3 days", P.COLORS["accent"])]
for y, lab, c in lanes:
    ax.text(-0.4, y, lab, fontsize=8, va="center", ha="left", color=c, weight="semibold")
xs = {"R": (2.4, 3.4), "S": (3.6, 2.3), "G": (6.4, 1.2)}
acts = {"R": "note pass quality;\nno spacecraft action",
        "S": "S2+: hold patching, flag imager data\nS3+: extra scrub, OBC watch",
        "G": "G3+: refresh OD after storm,\nwiden mag FDIR, expect drag"}
for k, (x, y) in xs.items():
    c = {"R": P.COLORS["accent_5"], "S": P.COLORS["accent_2"], "G": P.COLORS["accent"]}[k]
    ax.add_patch(plt.Rectangle((x, y - 0.35), 3.6, 0.7, fc="white", ec=c, lw=1.5))
    ax.text(x + 1.8, y, acts[k], fontsize=7.5, ha="center", va="center")
ax.annotate("", xy=(10.3, 0.35), xytext=(2.4, 0.35), arrowprops=dict(arrowstyle="->", lw=1))
for x, lab in ((2.4, "flare"), (3.6, "+0.5 h"), (6.4, "+1 day"), (9.6, "+3 days")):
    ax.plot([x, x], [0.28, 0.42], color=P.COLORS["ink"], lw=1)
    ax.text(x, 0.08, lab, fontsize=8, ha="center")
print(P.save(fig, "fig_d3_16_2_swx_timeline", VOL / "figures" / "out", strict=False))
