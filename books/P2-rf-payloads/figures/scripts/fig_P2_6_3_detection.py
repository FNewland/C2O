#!/usr/bin/env python3
"""Fig 6.3 -- single-pass ship detection probability vs ships in view, 513 km and 950 km (data: ch06_ais.json)."""
import json
import p2style as S
import matplotlib.pyplot as plt

S.apply()
d = json.load(open(S.ANALYSIS / "ch06_ais.json"))
D = d["D_dense"]
fig, ax = plt.subplots(figsize=(6.8, 3.6))
ax.semilogx(D["n"], D["pd_513"], color=S.COL["blue"], label="EOSAT-1, 513 km: ships detected in one pass")
ax.semilogx(D["n"], D["pd_950"], color=S.COL["orange"], ls="--", label="Same model at 950 km (ITU-R M.2084 geometry)")
ax.semilogx(D["n"], D["pmsg_513"], color=S.COL["grey"], ls=":", label="513 km: single-message success")
ax.axhline(0.8, color=S.COL["ink"], lw=0.7)
ax.plot([1420], [0.8], "o", color=S.COL["ink"], ms=5)
ax.annotate("M.2084: 1420 ships", xy=(1420, 0.8), xytext=(380, 0.55), fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.6))
ax.set_xlabel("Ships in the footprint (Class A, 7 s mean reporting interval)")
ax.set_ylabel("Probability")
ax.set_ylim(0, 1.02)
ax.set_xlim(50, 8000)
ax.legend(fontsize=7.5, loc="lower left")
fig.tight_layout()
S.save(fig, "fig_P2_6_3_detection")
