#!/usr/bin/env python3
"""Fig 7.2 -- probability of an ungarbled squitter, and of at least one position update in 1, 4 and 8 s,
versus aircraft in the usable footprint (model of ch07_adsb.py)."""
import math
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
n = np.geomspace(20, 5000, 300)
pc = np.exp(-2 * n * 6.2 * 120e-6) * (1 - 3.083127341201308e-4)
fig, ax = plt.subplots(figsize=(6.8, 3.4))
ax.semilogx(n, pc, color=S.COL["ink"], label="One squitter ungarbled")
for T, c in ((1, S.COL["orange"]), (4, S.COL["blue"]), (8, S.COL["green"])):
    ax.semilogx(n, 1 - (1 - pc) ** (2 * T), color=c, label=f"≥ 1 position report in {T} s")
ax.axhline(0.95, color=S.COL["grey"], lw=0.7, ls="--")
ax.set_xlabel("Aircraft in the usable footprint (6.2 squitters/s each)")
ax.set_ylabel("Probability"); ax.set_ylim(0, 1.02); ax.set_xlim(20, 5000)
ax.legend(fontsize=7.5, loc="lower left")
fig.tight_layout()
S.save(fig, "fig_P2_7_2_garbling")
