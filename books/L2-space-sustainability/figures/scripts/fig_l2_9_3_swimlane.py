#!/usr/bin/env python3
"""Fig 9.3 -- operator obligations in a conjunction, as a swimlane diagram. Content from
ESSB-ST-U-007 5.3.3.3 (4 h assessment, 12 h, ephemeris distribution, coordination order),
the NASA CA handbook (Pc 1E-04, ephemeris sharing, maneuverability flags) and the TraCSS FAQ.
No data plotted."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "out" / "fig_l2_9_3_swimlane.png"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8})
lanes = ["Screening service\n(Space-Track / TraCSS)", "EOSAT-1 operator\n(FD, FDYN)",
         "Other operator\n(if active)", "EOSAT-1\nspacecraft"]
fig, ax = plt.subplots(figsize=(7.4, 4.4))
ax.set_xlim(0, 10.6); ax.set_ylim(0, 4); ax.axis("off")
for i, lab in enumerate(lanes):
    y = 3 - i
    ax.add_patch(plt.Rectangle((0, y), 10.6, 1, fc="#f4f7fb" if i % 2 == 0 else "white",
                               ec="#bdbdbd", lw=0.6))
    ax.text(0.08, y + 0.5, lab, va="center", fontsize=7, weight="bold", color="#1f1f1f")
BL = "#1f4e79"
def box(x, lane, text, w=1.6, fc="white", ec=BL):
    y = 3 - lane + 0.18
    ax.add_patch(FancyBboxPatch((x, y), w, 0.64, boxstyle="round,pad=0.02", fc=fc, ec=ec, lw=1))
    ax.text(x + w / 2, y + 0.32, text, ha="center", va="center", fontsize=6.6)
    return (x, y, w)
def arrow(p, q):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="->", color="#444", lw=0.8))
b0 = box(2.0, 3, "Ephemeris (ODM)\nshared daily,\nmanoeuvre plans")
b1 = box(2.0, 0, "Screen catalogue\nand O/O ephemerides;\nissue CDM")
b2 = box(3.7, 1, "Triage + assess Pc\nwithin 4 h of warning\n(5.3.3.3j)")
b3 = box(5.4, 1, "Pc > 1e-4?\ndesign options;\nscreen each option")
b4 = box(5.4, 2, "Coordinate plan;\nwho moves agreed\n(5.3.3.3o)")
b5 = box(7.1, 1, "FD decision;\nupload burn\n(NOM-004)", fc="#fdf0e6", ec="#c55a11")
b6 = box(7.1, 3, "Preheat 20 min,\narm, burn in\nsunlight")
b7 = box(8.8, 1, "Post-burn OD;\nshare new ephemeris;\nclose event")
b8 = box(8.8, 0, "Rescreen with\nnew ephemeris")
mid = lambda b, side: (b[0] + (b[2] if side == "r" else 0), b[1] + 0.32)
top = lambda b: (b[0] + b[2] / 2, b[1] + 0.64)
bot = lambda b: (b[0] + b[2] / 2, b[1])
arrow(top(b0), bot(b1))
arrow(mid(b1, "r"), (b2[0], b2[1] + 0.2))
arrow(mid(b2, "r"), mid(b3, "l"))
arrow(bot(b3), top(b4))
arrow(mid(b3, "r"), mid(b5, "l"))
arrow(bot(b5), top(b6))
arrow((b6[0] + b6[2], b6[1] + 0.5), (b7[0] + 0.2, b7[1]))
arrow(top(b7), bot(b8))
ax.text(2.95, 1.12, "If EOSAT-1 cannot manoeuvre:\nflag it non-manoeuvrable, send\nstatus and ephemerides\n(5.3.3.3j.3); the other operator\nthen carries the burden.",
        fontsize=6.4, style="italic", color="#444")
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01); fig.savefig(OUT, dpi=200); print(OUT)
