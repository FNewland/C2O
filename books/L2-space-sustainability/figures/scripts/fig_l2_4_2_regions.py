#!/usr/bin/env python3
"""Figure 4.2 -- IADC protected regions to scale (IADC2025 3.3.2): Region A, LEO, from the
surface to 2 000 km; Region B, GEO, 35 786 +/- 200 km between latitudes -15 and +15 deg.
EOSAT-1's 513 km orbit and its 390 km disposal perigee in the inset. Meridional section."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Wedge, Circle  # noqa: E402

c.apply_style()
C = c.COLORS
RE = 6378.137
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.7), gridspec_kw={"width_ratios": [1.25, 1]})
for ax in (a1, a2):
    ax.set_aspect("equal")
    ax.axis("off")
R_geo = RE + 35786
a1.add_patch(Wedge((0, 0), R_geo + 200, -15, 15, width=400, fc=C["accent_2"], ec=C["accent_2"], lw=1.5))
a1.add_patch(Wedge((0, 0), R_geo + 200, 165, 195, width=400, fc=C["accent_2"], ec=C["accent_2"], lw=1.5))
a1.add_patch(Circle((0, 0), RE + 2000, fc=C["band"], ec=C["accent"], lw=0.8))
a1.add_patch(Circle((0, 0), RE, fc="#d9e2ea", ec=C["ink"], lw=0.6))
th = np.linspace(0, 2 * math.pi, 400)
a1.plot(R_geo * np.cos(th), R_geo * np.sin(th), color=C["grey"], lw=0.5, ls=":")
a1.set_xlim(-46000, 46000)
a1.set_ylim(-30000, 30000)
a1.text(R_geo * 0.98, 13000, "Region B (GEO)\n35 786 ± 200 km\nlatitude ±15°", fontsize=7, ha="center")
a1.text(0, -11200, "Region A (LEO)\nsurface to 2 000 km", fontsize=7, ha="center", va="top")
a1.text(0, 0, "Earth", fontsize=7, ha="center", va="center")
a1.set_title("Protected regions, to scale", fontsize=8.5, loc="left")
# inset: LEO
a2.add_patch(Wedge((0, 0), RE + 2000, 40, 140, fc=C["band"], ec=C["accent"], lw=0.8))
a2.add_patch(Wedge((0, 0), RE, 40, 140, fc="#d9e2ea", ec=C["ink"], lw=0.6))
t2 = np.linspace(math.radians(40), math.radians(140), 200)
for h, col, ls, lab in ((513, C["accent_2"], "-", "EOSAT-1, 513 km"), (390, C["accent_4"], "--", "disposal perigee, 390 km"),
                        (2000, C["accent"], "-", "")):
    if lab:
        a2.plot((RE + h) * np.cos(t2), (RE + h) * np.sin(t2), color=col, lw=1.1, ls=ls, label=lab)
a2.set_xlim(-6400, 6400)
a2.set_ylim(4000, 8600)
a2.text(0, RE + 2000 + 80, "2 000 km", fontsize=7, ha="center", va="bottom", color=C["accent"])
a2.legend(fontsize=6.8, loc="lower center", bbox_to_anchor=(0.5, -0.08))
a2.set_title("LEO region, enlarged", fontsize=8.5, loc="left")
c.save(fig, "fig_l2_4_2_regions")
