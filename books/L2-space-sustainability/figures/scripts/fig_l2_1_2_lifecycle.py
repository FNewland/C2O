#!/usr/bin/env python3
"""Figure 1.2 -- EOSAT-1 life cycle (ECSS phases 0-F and reviews) with the sustainability
decision points. Phase and review names: ECSS-M-ST-10C; SDMP approval at SRR and SDMR at AR or
QAR: ESA/ADMIN/IPOL(2023)1 section 6.4; NOM-014 and EOL-001..003: O1 Chapter 19. Not to scale."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
fig, ax = plt.subplots(figsize=(7.4, 3.6))
ax.set_xlim(-0.2, 15.2)
ax.set_ylim(-3.3, 2.6)
ax.axis("off")

phases = [("0", 0, 1.4, "Mission an."), ("A", 1.4, 3.0, "Feasibility"),
          ("B", 3.0, 4.8, "Prelim. def."), ("C", 4.8, 6.6, "Detailed def."),
          ("D", 6.6, 8.6, "Qualif., prod."), ("E", 8.6, 12.0, "Utilisation (2 yr active)"),
          ("F", 12.0, 15.0, "Disposal")]
for i, (p, x0, x1, name) in enumerate(phases):
    col = C["band"] if i % 2 == 0 else "#f6f6f6"
    if p == "F":
        col = C["band_2"]
    ax.add_patch(plt.Rectangle((x0, 0), x1 - x0, 0.8, fc=col, ec=C["grey_light"], lw=0.6))
    ax.text((x0 + x1) / 2, 0.55, f"Phase {p}", ha="center", va="center", fontsize=8, fontweight="bold")
    ax.text((x0 + x1) / 2, 0.2, name, ha="center", va="center", fontsize=5.9, color=C["grey"])

reviews = [("MDR", 1.4), ("PRR", 3.0), ("SRR", 3.9), ("PDR", 4.8), ("CDR", 6.6), ("QR", 7.5),
           ("AR", 8.2), ("ORR", 8.9), ("ELR", 12.0)]
seen = {}
for r, x in reviews:
    k = seen.get(x, 0)
    seen[x] = k + 1
    ax.plot([x, x], [0.8, 1.1 + 0.3 * k], color=C["ink"], lw=0.6)
    ax.plot(x, 1.1 + 0.3 * k, marker="v", color=C["ink"], ms=4)
    ax.text(x, 1.22 + 0.3 * k, r, ha="center", va="bottom", fontsize=6.8)

points = [
    (0.7, "Orbit choice sets\nnatural lifetime\n(4.95 / 14.15 yr)"),
    (3.9, "SDMP approved\nat SRR (ESA)"),
    (4.6, "Disposal capability\nand reserve sized\n(34.3 m/s, 38 m/s)"),
    (7.7, "Passivation and\ndemise verified;\nSDMR at AR/QAR"),
    (10.3, "Collision avoidance,\nreserve kept,\nextension reassessed"),
    (12.6, "NOM-014 burns,\nEOL-001 passivation,\nEOL-002 silence"),
    (14.4, "Re-entry 1.5-4.2 yr\nlater; EOL-003\nreports"),
]
for i, (x, t) in enumerate(points):
    y = -0.55 - (i % 2) * 1.35
    ax.plot([x, x], [0, y + 0.05], color=C["accent_2"], lw=0.7, ls=":")
    ax.plot(x, 0, "o", color=C["accent_2"], ms=4)
    ax.text(x, y, t, ha="center", va="top", fontsize=6.5, color=C["ink"], linespacing=1.25)
c.save(fig, "fig_l2_1_2_lifecycle")
