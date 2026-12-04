#!/usr/bin/env python3
"""Figure 2.2 -- residence-weighted spatial density of catalogued objects vs altitude (25 km
bands), by group, with EOSAT-1's operational shell and its disposal perigee marked.
Data: GCAT currentcat.tsv (1 Dec 2026, CC BY 4.0) processed by analysis/ch02_population.py."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
p = json.loads((c.ANALYSIS / "ch02_profile.out.json").read_text())
e = np.array(p["edges_km"])
mid = 0.5 * (e[:-1] + e[1:])
RE = 6378.137
vol = 4 / 3 * math.pi * ((RE + e[1:]) ** 3 - (RE + e[:-1]) ** 3)
N = {k: np.array(v) for k, v in p["N_by_group"].items()}
fig, ax = plt.subplots(figsize=(7.0, 3.6))
groups = [("P", "Payloads", C["accent"]), ("D", "Fragmentation debris", C["accent_2"]),
          ("R", "Rocket bodies", C["grey"]), ("C", "Mission-related components", C["accent_3"])]
for k, lab, col in groups:
    y = np.where(N[k] > 0, N[k] / vol, np.nan)
    ax.step(mid, y, where="mid", color=col, lw=1.1, label=lab)
tot = sum(N.values()) / vol
ax.step(mid, tot, where="mid", color=C["ink"], lw=1.6, label="All catalogued")
ax.set_yscale("log")
ax.set_xlim(150, 2000)
ax.set_ylim(1e-10, 1e-6)
ax.axvspan(503, 530, color=C["band_2"], zorder=0)
ax.axvline(513, color=C["accent_2"], lw=0.8, ls="--")
ax.axvline(390, color=C["accent_4"], lw=0.8, ls=":")
ax.text(535, 3.5e-7, "EOSAT-1\n513 km", fontsize=7, color=C["accent_2"])
ax.text(385, 3.5e-7, "disposal\nperigee 390 km", fontsize=7, color=C["accent_4"], ha="right")
ax.set_xlabel("Altitude (km)")
ax.set_ylabel(r"Spatial density (objects km$^{-3}$)")
ax.legend(fontsize=7, loc="upper right", ncol=1)
c.save(fig, "fig_l2_2_2_density")
