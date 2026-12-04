#!/usr/bin/env python3
"""Figure 2.1: software V-model with the ECSS-E-ST-40C Rev.1 reviews (SRR, PDR with SWRR, CDR with
DDR, TRR/TRB, QR, AR). Drawn from first principles; review names from ECSS-E-40 (SOURCES)."""
from _s7fig import plt, box, arrow, COLORS, save
fig, ax = plt.subplots(figsize=(10, 5.4)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
L = [("System requirements\nallocated to software\n(requirements baseline)", 0.2, 4.6, "SRR"),
     ("Software requirements\nspecification\n(technical specification)", 1.0, 3.5, "PDR (SWRR)"),
     ("Software architecture\nand interfaces", 1.8, 2.4, "PDR"),
     ("Detailed design", 2.6, 1.3, "CDR (DDR)")]
R = [("Validation against the\nrequirements baseline\n(system level)", 8.0, 4.6, "QR / AR"),
     ("Validation against the\ntechnical specification", 7.2, 3.5, "TRR / TRB, CDR"),
     ("Software integration\ntesting", 6.4, 2.4, "CDR"),
     ("Unit testing", 5.6, 1.3, "CDR")]
for (t, x, y, r) in L:
    box(ax, x, y, 1.8, 0.85, t, fs=7.2)
    ax.text(x + 0.9, y - 0.18, r, ha="center", fontsize=7.5, color=COLORS["accent_2"], weight="semibold")
for (t, x, y, r) in R:
    box(ax, x, y, 1.8, 0.85, t, fs=7.2, fc="white")
    ax.text(x + 0.9, y - 0.18, r, ha="center", fontsize=7.5, color=COLORS["accent_2"], weight="semibold")
box(ax, 4.15, 0.1, 1.7, 0.75, "Coding\n(code, unit tests)", fc=COLORS["band_2"], ec=COLORS["accent_2"], fs=7.6)
for (a, b) in zip(L, R):
    arrow(ax, (b[1], b[2] + 0.42), (a[1] + 1.8, a[2] + 0.42), ls="--", color=COLORS["grey_light"])
ax.text(5.0, 5.75, "Each right-hand activity verifies the left-hand product at the same level", ha="center", fontsize=8.5, color=COLORS["grey"])
save(fig, "fig_s7_02_1_vmodel")
