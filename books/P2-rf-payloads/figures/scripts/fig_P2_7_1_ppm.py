#!/usr/bin/env python3
"""Fig 7.1 -- 1090ES DF17 frame: preamble and pulse-position modulation of the first bits, and the field
layout of the 112-bit frame (drawn from first principles; example frame from ch07_adsb.py)."""
import numpy as np
import p2style as S
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

S.apply()
EX = "8D4840D6202CC371C32CE0576098"
bits = bin(int(EX, 16))[2:].zfill(112)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 3.9), gridspec_kw={"height_ratios": [1.5, 1]})
t = np.arange(0, 8 + 16, 0.01)
y = np.zeros_like(t)
for p in (0.0, 1.0, 3.5, 4.5):
    y[(t >= p) & (t < p + 0.5)] = 1
for i, b in enumerate(bits[:16]):
    s = 8 + i + (0 if b == "1" else 0.5)
    y[(t >= s) & (t < s + 0.5)] = 1
a1.fill_between(t, 0, y, step="pre", color=S.COL["blue"], alpha=0.7, lw=0)
for i, b in enumerate(bits[:16]):
    a1.text(8.5 + i, 1.12, b, ha="center", fontsize=7.5)
a1.axvline(8, color=S.COL["grey"], ls=":")
a1.text(4, 1.3, "Preamble, 8 µs", ha="center", fontsize=8)
a1.text(16, 1.3, "Data bits (first 16 of 112), 1 µs each", ha="center", fontsize=8)
a1.set_ylim(0, 1.45); a1.set_yticks([]); a1.set_xlim(-0.3, 24.3)
a1.set_xlabel("Time (µs)"); a1.grid(False); a1.spines["left"].set_visible(False)
fields = [("DF\n5", 5, S.COL["gold"]), ("CA\n3", 3, S.COL["gold"]), ("ICAO address\n24", 24, S.COL["green"]),
          ("ME (message): type code + payload\n56", 56, S.COL["blue"]), ("Parity (CRC-24)\n24", 24, S.COL["orange"])]
x = 0
for n_, w, c in fields:
    a2.add_patch(Rectangle((x, 0), w, 1, fc=c, alpha=0.5, ec=S.COL["ink"], lw=0.7))
    a2.text(x + w / 2, 0.5, n_, ha="center", va="center", fontsize=7.2)
    x += w
a2.set_xlim(-1, 113); a2.set_ylim(-0.1, 1.1); a2.set_yticks([])
a2.set_xlabel("Bit position in the 112-bit DF17 frame"); a2.grid(False); a2.spines["left"].set_visible(False)
fig.tight_layout()
S.save(fig, "fig_P2_7_1_ppm")
