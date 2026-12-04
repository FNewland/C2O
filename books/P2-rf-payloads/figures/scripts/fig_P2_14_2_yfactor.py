#!/usr/bin/env python3
"""Fig 14.2 -- Y-factor set-up for the AIS front end and the noise powers in the two states
(schematic; numbers from analysis/ch14_yfactor.json)."""
import json
import p2style as S
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

S.apply()
d = json.load(open(S.ANALYSIS / "ch14_yfactor.json"))
fig, ax = plt.subplots(figsize=(7.4, 2.9))
ax.set_xlim(0, 10.6); ax.set_ylim(0, 4); ax.axis("off")

def box(x, y, w, h, txt, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=S.COL["ink"], lw=0.9))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=7.6)

box(0.1, 2.2, 1.6, 1.1, "Noise source\nENR 15 dB\n(28 V on/off)", S.COL["band2"])
box(2.2, 2.2, 1.4, 1.1, "LC low-pass\n230 MHz\n0.3 dB", S.COL["band"])
box(4.0, 2.2, 1.2, 1.1, "LNA\nPSA4-5043+", S.COL["band"])
box(5.6, 2.2, 1.2, 1.1, "SAW\n162 MHz", S.COL["band"])
box(7.2, 2.2, 1.5, 1.1, "AD9361-class\nRFIC + DDC\n25 kHz channel", S.COL["band"])
box(9.1, 2.2, 1.4, 1.1, "Channel power\nestimate\n(SDR, 1 s)", "#eef6ee")
for x0, x1 in ((1.7, 2.2), (3.6, 4.0), (5.2, 5.6), (6.8, 7.2), (8.7, 9.1)):
    ax.annotate("", xy=(x1, 2.75), xytext=(x0, 2.75), arrowprops=dict(arrowstyle="->", lw=0.9))
ax.text(4.9, 3.55, "Payload under test: antenna port replaced by the noise source; the payload's own SDR measures power",
        ha="center", fontsize=7.6)
th = 290 * (1 + 10 ** 1.5)
te = d["lpf_Te_K"]
ax.text(0.1, 1.45, f"Source on:  $T_h$ = {th:,.0f} K;  noise power $\\propto T_h + T_e$ = {th + te:,.0f} K", fontsize=7.8)
ax.text(0.1, 1.0, f"Source off:  $T_c$ = 290 K;  noise power $\\propto T_c + T_e$ = {290 + te:,.0f} K", fontsize=7.8)
ax.text(0.1, 0.45, f"Y = {d['lpf_Y_lin']:.2f} ({d['lpf_Y_dB']:.2f} dB)  →  $T_e$ = {te:.1f} K, NF = {d['lpf_NF_dB']:.2f} dB",
        fontsize=8.2, color=S.COL["blue"])
fig.tight_layout()
S.save(fig, "fig_P2_14_2_yfactor")
