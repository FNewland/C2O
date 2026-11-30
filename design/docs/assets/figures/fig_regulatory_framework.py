"""Canadian space regulatory framework — hub-and-spoke schematic (Ch 2 §2.5).

A central "space activity" node is connected to the five federal bodies that
regulate it (CSA, ISED, GAC, DND/DRDC, Transport Canada), each box naming its
statute, and to the three international bodies (ITU, UN COPUOS, MTCR) whose
instruments reach a Canadian mission through ISED and GAC or through treaty
obligations.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()

# Inch grid at about the print width (5.3 in -> 4.42 in): 8.5 pt body prints at ~7 pt.
W_FIG, H_FIG = 5.3, 4.99
fig = plt.figure(figsize=(W_FIG, H_FIG))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_FIG)
ax.set_ylim(0, H_FIG)
ax.axis("off")
PAD = 0.03


def box(x, top, w, h, title, body, fc, fs_t=9, fs_b=8.5):
    ax.add_patch(FancyBboxPatch((x + PAD, top - h + PAD), w - 2 * PAD, h - 2 * PAD,
                                boxstyle=f"round,pad={PAD}",
                                facecolor=fc, edgecolor=fc, linewidth=1.2, zorder=2))
    ax.text(x + w / 2, top - 0.15, title, ha="center", va="center",
            fontsize=fs_t, fontweight="bold", color="white", zorder=3)
    ax.text(x + w / 2, top - 0.29, body, ha="center", va="top",
            fontsize=fs_b, color="white", linespacing=1.15, zorder=3)


def line(p, q, color=COLORS["grey"], style="-", lw=1.3):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=color, linestyle=style,
            linewidth=lw, zorder=1, solid_capstyle="round")


W, H = 1.72, 1.0
XS = [0.0, 1.79, 3.58]
CX = W_FIG / 2

# --- international bodies (top row) -----------------------------------------
ax.text(CX, H_FIG - 0.02, "International bodies", ha="center", va="top",
        fontsize=9.5, fontweight="bold", color=COLORS["accent_2"])
intl = [
    ("ITU", "Radio Regulations,\nMIFR; filed by ISED\nfor Canada", "--"),
    ("UN COPUOS", "treaties: registration;\ndebris-mitigation\nguidelines", "-"),
    ("MTCR", "missile-technology\ncontrols; ECL\nGroup 6, via GAC", "--"),
]
yi = H_FIG - 0.27
cy_top = yi - H - 0.42                      # top of the central node
for x, (name, body, ls) in zip(XS, intl):
    box(x, yi, W, H, name, body, COLORS["accent_2"])
    line((x + W / 2, yi - H + PAD), (CX + (x - XS[1]) * 0.25, cy_top), color=COLORS["accent_2"], style=ls)

# --- central node -----------------------------------------------------------
cw, chh = 2.45, 0.66
box(CX - cw / 2, cy_top, cw, chh, "Space activity",
    "design · build · launch\noperate · distribute data",
    COLORS["ink"], fs_t=9.5, fs_b=8.5)

# --- federal bodies (two rows inside a band) --------------------------------
band_top = cy_top - chh - 0.18
ax.add_patch(FancyBboxPatch((0.0, 0.0), W_FIG, band_top, boxstyle="round,pad=0.0",
                            facecolor=COLORS["band"], edgecolor="none", zorder=0))
line((CX, cy_top - chh + PAD), (CX, band_top), lw=2.0)
ax.text(CX, band_top - 0.06, "Federal regulators and their statutes", ha="center", va="top",
        fontsize=9.5, fontweight="bold", color=COLORS["accent"])
federal = [
    ("CSA", "Canadian Space Agency\nAct: coordination,\npolicy, funding"),
    ("ISED", "Radiocommunication\nAct: spectrum and\nradio licences"),
    ("GAC", "RSSSA: remote-sensing\nlicence; Export and\nImport Permits Act"),
    ("PSPC", "Controlled Goods\nProgram (Defence\nProduction Act)"),
    ("DND / DRDC", "National Defence Act;\ndual-use technology,\nsecurity"),
    ("Transport Canada", "launch and re-entry\n(Bill C-28, not yet\nin force)"),
]
row1 = band_top - 0.33
for k, (name, body) in enumerate(federal):
    x = XS[k % 3]
    top = row1 if k < 3 else row1 - H - 0.06
    box(x, top, W, H, name, body, COLORS["accent"])

save(fig, Path(__file__).stem, pad=0.05)
