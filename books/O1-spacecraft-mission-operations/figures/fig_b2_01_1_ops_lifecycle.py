"""Figure 1.1 — The operations lifecycle (Chapter 1 §1.2). Not to scale.
Phases and card families from Table 1.1; reviews from Table 12.3."""
from b2_common import *

NAME = "fig_b2_01_1_ops_lifecycle"
H = 2.75
fig, ax = canvas(H)

# phase bar geometry (x positions in inches, not to scale)
x0, x1 = 0.05, W - 0.05
segs = [  # (label, x_start, x_end, face, edge)
    ("Pre-launch\npreparation", 0.05, 1.30, BAND, BLUE),
    ("LEOP", 1.40, 1.95, BAND2, ORANGE),
    ("Commis-\nsioning", 1.95, 2.70, BAND2, ORANGE),
    ("Routine operations\n(mission lifetime)", 2.70, 4.45, "#e6f2e6", GREEN),
    ("End of life,\ndisposal", 4.45, 5.25, "#efe6f3", PURPLE),
]
yb, hb = 1.18, 0.46
for lab, a, b, face, edge in segs:
    box(ax, a, yb, b - a, hb, lab, face=face, edge=edge, style="rect", fs=FS)

# launch marker
xl = 1.35
line(ax, [xl, xl], [yc - 0.02 if False else 0.86, yb + hb + 0.05], color=INK, lw=1.2)
label(ax, xl - 0.05, 0.93, "Launch", fs=FS, weight="bold", ha="right")

# ECSS phases above
yp = 2.30
for lab, a, b in (("Phase D", 0.05, 1.35), ("Phase E", 1.35, 4.45), ("Phase F", 4.45, 5.25)):
    line(ax, [a + 0.02, b - 0.02], [yp, yp], color=GREY, lw=1.0)
    for xx in (a + 0.02, b - 0.02):
        line(ax, [xx, xx], [yp - 0.05, yp + 0.05], color=GREY, lw=1.0)
    label(ax, (a + b) / 2, yp + 0.06, lab, fs=FS, color=GREY, va="bottom", bg="white")
label(ax, 0.05, H - 0.06, "ECSS project phases", fs=FS_SMALL, color=GREY, ha="left", va="top", italic=True)

# review diamonds on the top edge of the bar
reviews = [("ORR", 1.05), ("FRR", 1.20), ("LRR", 1.30), ("End of\nLEOP", 1.95),
           ("CRR", 2.70), ("ELR", 4.45)]
for lab, x in reviews:
    diamond(ax, x, yb + hb, 0.11, 0.11, face=INK, edge=INK)
# labels above the diamonds, staggered to avoid collisions
lab_pos = {"ORR": (0.78, 1.82), "FRR": (1.12, 1.82), "LRR": (1.50, 1.82),
           "End of\nLEOP": (1.98, 1.82), "CRR": (2.70, 1.82), "ELR": (4.45, 1.82)}
for lab, x in reviews:
    lx, ly = lab_pos[lab]
    line(ax, [x, lx], [yb + hb + 0.06, ly - 0.05], color=GREY, lw=0.6)
    label(ax, lx, ly, lab, fs=FS_SMALL, va="bottom", ls=1.0)

# contingency band beneath, launch to disposal
yc = 0.80
ax.add_patch(Rectangle((1.40, yc), 5.25 - 1.40, 0.26, facecolor="white", edgecolor=SEV_R_EDGE,
                       hatch="////", lw=0.9, zorder=2))
label(ax, 3.32, yc + 0.13, "Contingency and emergency operations", fs=FS,
      bg="white", z=6)

# card families below
yf = 0.42
fam = [("All cards\n(validation)", 0.05, 1.30), ("LEOP", 1.40, 1.95), ("COM", 1.95, 2.70),
       ("NOM", 2.70, 4.45), ("NOM-014,\nEOL", 4.45, 5.25)]
for lab, a, b in fam:
    label(ax, (a + b) / 2, yf, lab, fs=FS, va="center", ls=1.0)
label(ax, 3.32, 0.10, "CTG and EMG cards: contingency band", fs=FS_SMALL, color=SEV_R_EDGE)
label(ax, 0.05, 0.10, "EOSAT-1 card families", fs=FS_SMALL, color=GREY, ha="left", italic=True)
label(ax, W - 0.05, H - 0.06, "Not to scale", fs=FS_SMALL, color=GREY, ha="right", va="top", italic=True)

save(fig, NAME)
