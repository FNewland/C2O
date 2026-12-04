#!/usr/bin/env python3
"""Fig 7.3 -- taxonomy of radiation effects on electronics (cumulative vs single-event; soft vs
hard), with the OBC hardware response to each. Schematic drawn with matplotlib patches."""
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

apply()
fig, ax = plt.subplots(figsize=(7.0, 3.9)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6)
def box(x, y, w, h, t, col, fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=col, ec=C["ink"], lw=0.6))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
def line(x1, y1, x2, y2): ax.plot([x1, x2], [y1, y2], color=C["grey"], lw=0.7)
box(3.8, 5.2, 2.4, 0.6, "Radiation effects", "white", 9)
box(0.5, 4.1, 3.0, 0.6, "Cumulative", C["band"], 9); box(6.0, 4.1, 3.4, 0.6, "Single-event effects (SEE)", C["band"], 9)
line(5.0, 5.2, 2.0, 4.7); line(5.0, 5.2, 7.7, 4.7)
box(0.1, 2.9, 1.8, 0.8, "TID\ntotal ionising\ndose", "white"); box(2.1, 2.9, 1.8, 0.8, "DD\ndisplacement\ndamage", "white")
line(2.0, 4.1, 1.0, 3.7); line(2.0, 4.1, 3.0, 3.7)
box(4.4, 2.9, 2.5, 0.8, "Soft\n(non-destructive)\nSEU, MBU, SET, SEFI", "white")
box(7.2, 2.9, 2.6, 0.8, "Hard (potentially\ndestructive)\nSEL, SEB, SEGR", "white")
line(7.7, 4.1, 5.65, 3.7); line(7.7, 4.1, 8.5, 3.7)
resp = [(1.0, "shielding;\nparts rated\nwith RDM ≥ 2"), (3.0, "end-of-life\nmargins on\noptocouplers,\ndetectors"),
        (5.65, "EDAC and scrub,\nTMR, watchdog,\nreset, reboot"), (8.5, "current limit and\nfast power cycle;\nimmune parts")]
for x, t in resp:
    box(x - 0.95, 1.0, 1.9, 1.2, t, "#fff8e6", 7); line(x, 2.9, x, 2.2)
ax.text(5.0, 0.55, "Hardware response (Chapter 8)", ha="center", fontsize=8, color=C["grey"])
save(fig, "fig_S6_07_3_see_taxonomy")
