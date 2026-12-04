#!/usr/bin/env python3
"""Figure 15.1: life of a nonconformance report under ECSS-Q-ST-10-09C Rev.1 (detection and
immediate actions, internal NRB, classification, customer NRB for majors, disposition,
actions, close-out). Drawn for this book from the clauses of the standard."""
from _d4style import plt, COLORS, save
from matplotlib.patches import FancyBboxPatch

B = {  # name: (x, y, text, colour)
    "det": (0.0, 3.0, "Detection\nmark, segregate,\nmake safe", "band"),
    "ncr": (2.3, 3.0, "NCR raised\n(Annex A form)", "band"),
    "inrb": (4.6, 3.0, "Internal NRB\ncause, consequence,\nclassify", "band"),
    "minor": (4.6, 1.2, "Minor:\ninternal NRB\ndisposes", "band"),
    "major": (7.0, 3.0, "Major:\nnotify customer\n(5 working days)", "band_2"),
    "cnrb": (9.3, 3.0, "Customer NRB\ndisposes; RFW\nif use-as-is/repair", "band_2"),
    "disp": (7.0, 1.2, "Disposition\nreturn, use as is,\nrework, repair, scrap", "band"),
    "act": (9.3, 1.2, "Actions done\nand verified;\ncorrective, preventive", "band"),
    "close": (11.6, 1.2, "Close-out\nby supplier PA;\nstatus list", "band"),
}
fig, ax = plt.subplots(figsize=(9.6, 3.9))
w, h = 2.05, 1.15
for k, (x, y, t, c) in B.items():
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", fc=COLORS[c],
                                ec=COLORS["accent_2"] if c == "band_2" else COLORS["accent"], lw=1.0))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=7)
def arrow(a, b, side=("r", "l")):
    xa, ya = B[a][0], B[a][1]; xb, yb = B[b][0], B[b][1]
    pa = {"r": (xa + w, ya + h / 2), "b": (xa + w / 2, ya), "l": (xa, ya + h / 2)}[side[0]]
    pb = {"l": (xb, yb + h / 2), "t": (xb + w / 2, yb + h), "r": (xb + w, yb + h / 2), "b": (xb + w / 2, yb)}[side[1]]
    ax.annotate("", xy=pb, xytext=pa, arrowprops=dict(arrowstyle="->", lw=0.9))
arrow("det", "ncr"); arrow("ncr", "inrb"); arrow("inrb", "major"); arrow("major", "cnrb")
arrow("inrb", "minor", ("b", "t")); arrow("minor", "disp"); arrow("cnrb", "disp", ("b", "r"))
arrow("disp", "act"); arrow("act", "close")
ax.text(5.75, 2.55, "in doubt,\nclassify major", fontsize=7.5, color=COLORS["grey"])
ax.set_xlim(-0.1, 13.6); ax.set_ylim(0.4, 4.3); ax.axis("off")
save(fig, "fig_d4_15_1_ncr_lifecycle")
