#!/usr/bin/env python3
"""Figure 15.1: software V-model with the test level that verifies each specification level,
the ECSS-E-ST-40C Rev.1 review at which it closes, and the EOSAT-1 test facility used.
Drawn from first principles; review names from ECSS-E-ST-40C Rev.1."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
left = [("system requirements\nallocated to software", 4.4), ("software requirements\nspecification (SRR, PDR)", 3.4),
        ("architectural design\n(PDR)", 2.4), ("detailed design\n(CDR)", 1.4)]
right = [("system validation on the flatsat / HIL\n(QR, AR)", 4.4), ("software validation against the\nrequirements baseline: SIL (QR)", 3.4),
         ("integration testing\n(component and bus)", 2.4), ("unit testing\n(coverage measured)", 1.4)]
for i, (t, y) in enumerate(left):
    box(ax, 0.3 + 0.55 * i, y, 2.6, 0.75, t, fc=COLORS["band"], fs=7.8)
for i, (t, y) in enumerate(right):
    box(ax, 6.9 - 0.55 * i, y, 2.8, 0.75, t, fc="white", fs=7.6)
box(ax, 3.9, 0.3, 2.2, 0.7, "code\n(coding standard, static analysis)", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=7.6)
for i, (_, y) in enumerate(left):
    xl = 0.3 + 0.55 * i + 2.6; xr = 6.9 - 0.55 * i
    ax.annotate("", xy=(xr, y + 0.37), xytext=(xl, y + 0.37),
                arrowprops=dict(arrowstyle="<->", color=COLORS["grey_light"], lw=1, ls="--"))
arrow(ax, (2.3, 1.4), (3.9, 0.8)); arrow(ax, (6.1, 0.8), (7.3, 1.4))
ax.text(5.0, 5.25, "each specification level is verified by the test level opposite it", ha="center", fontsize=8.5, color=COLORS["grey"])
save(fig, "fig_s7_15_1_levels")
