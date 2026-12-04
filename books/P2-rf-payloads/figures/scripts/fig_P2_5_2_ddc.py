#!/usr/bin/env python3
"""Fig 5.2 -- digital down-converter and channeliser for EOSAT-1/AIS (schematic, rates from ch05_adc_sdr.json)."""
import json
import p2style as S
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

S.apply()
e = json.load(open(S.ANALYSIS / "ch05_adc_sdr.json"))["E_ddc"]
fig, ax = plt.subplots(figsize=(8.0, 2.9))
ax.set_xlim(0, 12.8)
ax.set_ylim(0, 3.4)
ax.axis("off")
def box(x, y, w, t, c=S.COL["blue"]):
    ax.add_patch(FancyBboxPatch((x, y), w, 0.62, boxstyle="round,pad=0.02", fc="white", ec=c, lw=1.2))
    ax.text(x + w / 2, y + 0.31, t, ha="center", va="center", fontsize=7.6)
def arrow(x0, x1, y, lab=None):
    ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle="->", lw=0.9, color=S.COL["ink"]))
    if lab:
        ax.text((x0 + x1) / 2, y + 0.42, lab, ha="center", fontsize=6.4, color=S.COL["grey"])
for row, (yy, ch) in enumerate(((2.3, "AIS 1 (−25 kHz)"), (1.2, "AIS 2 (+25 kHz)"))):
    box(2.6, yy, 1.45, f"NCO mix\n{ch}")
    box(5.0, yy, 1.3, f"CIC ÷{e['R_cic']}\nN = {e['N_cic']}")
    box(7.25, yy, 1.4, "Half-band ÷2\n× 2 stages")
    box(9.6, yy, 1.3, "Channel FIR\n+ AGC")
    box(11.15, yy, 1.5, "GMSK demod,\nHDLC, CRC", S.COL["green"])
    arrow(1.75, 2.6, yy + 0.31, f"{e['fs_in']/1e6:.2f} MS/s")
    arrow(4.05, 5.0, yy + 0.31, f"{e['fs_in']/1e6:.2f} MS/s")
    arrow(6.3, 7.25, yy + 0.31, f"{e['fs_after_cic']/1e3:.0f} kS/s")
    arrow(8.65, 9.6, yy + 0.31, f"{e['fs_out']/1e3:.0f} kS/s")
    arrow(10.9, 11.2, yy + 0.31)
box(0.1, 1.75, 1.6, "AD9361 RX\n(per antenna)", S.COL["orange"])
ax.plot([1.7, 1.75], [2.06, 2.06], color=S.COL["ink"], lw=0.9)
ax.plot([1.75, 1.75], [1.51, 2.61], color=S.COL["ink"], lw=0.9)
ax.text(6.3, 0.45, "Repeated for the second antenna (diversity) and, as an option, for channels 75/76: 4 to 8 chains in one FPGA",
        ha="center", fontsize=7.2, color=S.COL["grey"])
S.save(fig, "fig_P2_5_2_ddc")
