#!/usr/bin/env python3
"""Figure 13.2 -- data flow through one tick of the simulator's eps_basic model
(schematic drawn from the source file sim/.../models/eps_basic.py)."""
from s3a_style import apply, save, plt, INK, C, BAND
from matplotlib.patches import FancyBboxPatch

apply()
fig, ax = plt.subplots(figsize=(7.8, 5.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")


def box(x, y, w, h, t, fc="white", fs=7.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=INK, lw=0.9))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)


def arr(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=0.9, color=INK))


box(0.1, 5.2, 2.2, 0.9, "orbit propagator\nsun fraction, beta\n(illumination authority)", BAND)
box(0.1, 3.9, 2.2, 0.9, "AOCS: true sun vector\nin body axes\n(0x02B3-B5)", BAND)
box(0.1, 2.6, 2.2, 0.9, "TCS, payload, TTC,\nprop: line demands\n(heater duty, modes)", BAND)
box(0.1, 1.3, 2.2, 0.9, "commands and\nfailure injections", BAND)
box(3.0, 4.5, 2.4, 1.5, "generation\nK x area x cos x sun fraction\nper face; wings on SADA\n(1 deg/s slew); ageing\nper sunlit hour; noise 0.5 %")
box(3.0, 2.4, 2.4, 1.5, "PDM lines (9)\nline power from config\nand live state; OC trip\n(current > threshold)")
box(6.1, 3.4, 2.0, 1.6, "battery\nnet = gen - load\ntaper above 90 % SoC\nx 0.94 on charge\nSoC in Wh / 100 Wh")
box(6.1, 1.3, 2.0, 1.6, "voltages\nOCV 24.0 + 9.6 SoC\n+ I x 0.05 ohm\n(- 3.7 V cell failure)\nbus = min(33.4, Vbat)")
box(8.5, 1.3, 1.4, 3.7, "protection\nUV / OV flags\nshed one line\nper tick\nhysteresis\n0.5 V\n\nevents,\ntelemetry\n(SID 1)", fs=7.0)
arr(2.3, 5.6, 3.0, 5.4); arr(2.3, 4.35, 3.0, 4.9); arr(2.3, 3.05, 3.0, 3.1); arr(2.3, 1.75, 3.0, 2.6)
arr(5.4, 5.2, 6.1, 4.6); arr(5.4, 3.1, 6.1, 3.9); arr(7.1, 3.4, 7.1, 2.9); arr(8.1, 2.1, 8.5, 2.1)
ax.annotate("", xy=(4.2, 2.4), xytext=(8.9, 1.3), arrowprops=dict(arrowstyle="->", lw=0.8, color=C[1],
            connectionstyle="arc3,rad=-0.35", ls="--"))
ax.text(6.4, 0.35, "load shed switches lines off (feedback to the PDM)", fontsize=7.0, color=C[1])
save(fig, "fig_s3_13_2_dataflow")
