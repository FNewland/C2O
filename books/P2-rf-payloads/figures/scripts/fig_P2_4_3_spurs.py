"""Fig 4.3 -- spur chart: EOSAT-1 transmitters (UHF beacon 437.5 MHz, S-band 2200 MHz,
ttc.yaml), their harmonics and mixing products |m f1 + n f2| up to order 7, the OBC
clock harmonics (80 MHz, series baseline) and the payload receive bands (AIS, ADS-B)."""
import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
fe = S.load_module("ch04_front_end")
f1, f2 = fe.F_BCN, fe.F_SB
fig, ax = plt.subplots(figsize=(8.0, 3.8))
for m in range(-7, 8):
    for n in range(-7, 8):
        o = abs(m) + abs(n)
        if 0 < o <= 7:
            f = m * f1 + n * f2
            if 0 < f < 5000:
                ax.plot([f, f], [0, 8 - o], color=S.COL["purple"] if n else S.COL["teal"], lw=0.9, alpha=0.8)
for k in range(1, 63):
    f = 80.0 * k
    ax.plot([f, f], [0, 0.6], color=S.COL["grey"], lw=0.6)
for name, (lo, hi), c in (("AIS (156.8, 162.0)", (156.7625, 162.0375), S.COL["orange"]),
                          ("ADS-B 1090", (1087.7, 1092.3), S.COL["green"])):
    ax.axvspan(lo - 3, hi + 3, color=c, alpha=0.35)
    ax.text((lo + hi) / 2, 7.4, name, rotation=90, ha="center", va="top", fontsize=7.5, color=c)
ax.text(437.5, 7.2, "beacon\n437.5", ha="center", fontsize=7, color=S.COL["teal"])
ax.text(2200, 7.2, "S-band\n2200", ha="center", fontsize=7, color=S.COL["purple"])
ax.text(12, 0.9, "OBC clock harmonics, 80 MHz (grey ticks); transmitter harmonics teal, mixing products purple", fontsize=7, color=S.COL["grey"])
ax.set_xscale("log"); ax.set_xlim(10, 5000); ax.set_ylim(0, 8)
ax.set_yticks(range(1, 8)); ax.set_yticklabels([str(8 - k) for k in range(1, 8)])
ax.set_ylabel("Order of the product |m|+|n|"); ax.set_xlabel("Frequency (MHz)")
ax.grid(axis="y", visible=False)
S.save(fig, "fig_P2_4_3_spurs")
