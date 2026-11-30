"""3U CubeSat envelope per the CubeSat Design Specification Rev 14 (Ch 12 §12.1.1).

Left: side view (X–Z) of the 100 × 100 × 340.5 mm body with the four
hard-anodised rails, the rail-end contact pads (stand-offs), the two
deployment switches on the −Z rail ends, the remove-before-flight (RBF) pin
access, the 6.5 mm protrusion envelope on the ±X/±Y faces between the rails,
and the CG limit (CDS Table 2, 3U: ±2 cm in X and Y, ±7 cm in Z). Right: end view (X–Y)
with the 8.5 × 8.5 mm rail cross-sections. Dimensions in mm, drawn to scale.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
from oer_style import apply_style, COLORS, save

apply_style()

W, L, RAIL, PROT = 100.0, 340.5, 8.5, 6.5
RAIL_COL = "#8d8d8d"
BODY_COL = "#eef2f6"

# One axes in mm (equal aspect) holding both views, sized for the 4.42 in print
# column: side view on the left, its call-outs in the right-hand column, the end
# view (same scale) below them.  All text 8.5 pt, view titles 9.5 pt.
FS = 8.5
X0, X1, Y0, Y1 = -32.0, 345.0, -100.0, 398.0
FIGW = 5.3
fig = plt.figure(figsize=(FIGW, FIGW * (Y1 - Y0) / (X1 - X0)))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(X0, X1)
ax.set_ylim(Y0, Y1)
ax.set_aspect("equal")
ax.axis("off")
ax2 = ax                     # end view drawn in the same axes, offset by (OX, OZ)
OX, OZ = 190.0, 0.0


def dim(a, p, q, text, offset=0, fs=FS, color=COLORS["ink"], rot=0):
    """Dimension line between p and q with the text at its midpoint."""
    a.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>", mutation_scale=8, color=color, lw=0.8,
                                shrinkA=0, shrinkB=0))
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    if rot == 90:
        a.text(mx + offset, my, text, ha="center", va="center", fontsize=fs, color=color,
               rotation=90, bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))
    else:
        a.text(mx, my + offset, text, ha="center", va="center", fontsize=fs, color=color,
               bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))


def callout(text, xy, xytext, color, ha="left", **kw):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=FS, color=color, ha=ha, va="center",
                linespacing=1.1,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0.9, mutation_scale=9, **kw))


XT = 122.0                   # left edge of the call-out column

# ------------------------------------------------------------------ side view
ax.add_patch(Rectangle((0, 0), W, L, facecolor=BODY_COL, edgecolor=COLORS["ink"], lw=1.2))
# rails (two visible edges in this view)
for x in (0, W - RAIL):
    ax.add_patch(Rectangle((x, 0), RAIL, L, facecolor=RAIL_COL, edgecolor=COLORS["ink"], lw=0.8))
# rail-end contact pads (stand-offs) at ±Z — part of the rails, inside the 340.5 mm length
for x in (0, W - RAIL):
    for y in (0, L - 7):
        ax.add_patch(Rectangle((x, y), RAIL, 7, facecolor=COLORS["ink"], edgecolor="none"))
# deployment switches on the −Z rail ends
for x in (RAIL / 2, W - RAIL / 2):
    ax.add_patch(Circle((x, -5), 3.2, facecolor=COLORS["accent_2"], edgecolor="none"))
ax.text(-28, -24, "deployment switches\n(−Z rail ends; CDS: at least\none, actuated in the deployer)",
        fontsize=FS, color=COLORS["accent_2"], ha="left", va="top", linespacing=1.1)
for xs, x_from in ((RAIL / 2, -14), (W - RAIL / 2, 60)):
    ax.add_patch(FancyArrowPatch((x_from, -23), (xs, -9.5), arrowstyle="-|>", mutation_scale=9,
                                 color=COLORS["accent_2"], lw=0.9, shrinkA=0, shrinkB=0))
# protrusion envelope on the ±X faces (6.5 mm beyond the face, between the rails)
for x0, sgn in ((W, +1), (0, -1)):
    ax.add_patch(Rectangle((x0 if sgn > 0 else x0 - PROT, RAIL), PROT, L - 2 * RAIL,
                           facecolor=COLORS["band_2"], edgecolor=COLORS["accent_2"], lw=0.8, ls="--"))
callout("6.5 mm protrusion\nenvelope on ±X/±Y faces\n(between rails, stowed)", (W + PROT, 262),
        (XT, 262), COLORS["accent_2"])
# RBF pin access (on a side face, near the +Z end)
ax.add_patch(Rectangle((W - RAIL - 14, 300), 8, 8, facecolor="white", edgecolor=COLORS["accent_4"], lw=1.2))
callout("RBF pin access\n(accessible in the deployer)", (W - RAIL - 6, 304), (XT, 312), COLORS["accent_4"])
# CG limit box about the geometric centre
cx, cz = W / 2, L / 2
ax.add_patch(Rectangle((cx - 20, cz - 70), 40, 140, facecolor="none", edgecolor=COLORS["accent_3"],
                       lw=1.2, ls="--"))
ax.plot(cx, cz, marker="+", ms=9, color=COLORS["accent_3"], mew=1.2)
callout("CG within ±2 cm (X, Y)\nand ±7 cm (Z) of the\ngeometric centre (3U)", (cx + 20, cz + 30),
        (XT, 207), COLORS["accent_3"])
# rails and pads
callout("hard-anodised Al rails\n(4 ×, 8.5 × 8.5 mm)", (W - RAIL / 2, 158), (XT, 166), COLORS["ink"])
callout("rail-end contact pads\n(stand-offs)", (W - RAIL / 2, L - 3), (XT, 355), COLORS["ink"])
# dimensions
dim(ax, (-16, 0), (-16, L), "340.5", rot=90, offset=-7)
dim(ax, (0, L + 24), (W, L + 24), "100", offset=7)
ax.text(W / 2, L + 44, "Side view (X–Z)", fontsize=9.5, fontweight="semibold", ha="center", va="bottom")
# body axes (shown beside the end view)
ax.add_patch(FancyArrowPatch((XT + 4, 8), (XT + 4, 40), arrowstyle="-|>", mutation_scale=10,
                             color=COLORS["grey"], lw=1))
ax.add_patch(FancyArrowPatch((XT + 4, 8), (XT + 30, 8), arrowstyle="-|>", mutation_scale=10,
                             color=COLORS["grey"], lw=1))
ax.text(XT + 4, 44, "+Z", fontsize=FS, color=COLORS["grey"], ha="center", va="bottom")
ax.text(XT + 33, 8, "+X", fontsize=FS, color=COLORS["grey"], ha="left", va="center")

# ------------------------------------------------------------------- end view
def R(x, y, w, h, **kw):
    ax2.add_patch(Rectangle((OX + x, OZ + y), w, h, **kw))


R(0, 0, W, W, facecolor=BODY_COL, edgecolor=COLORS["ink"], lw=1.2)
for x in (0, W - RAIL):
    for y in (0, W - RAIL):
        R(x, y, RAIL, RAIL, facecolor=RAIL_COL, edgecolor=COLORS["ink"], lw=0.8)
# protrusion envelopes on all four faces between the rails
env = dict(facecolor=COLORS["band_2"], edgecolor=COLORS["accent_2"], lw=0.8, ls="--")
R(W, RAIL, PROT, W - 2 * RAIL, **env)
R(-PROT, RAIL, PROT, W - 2 * RAIL, **env)
R(RAIL, W, W - 2 * RAIL, PROT, **env)
R(RAIL, -PROT, W - 2 * RAIL, PROT, **env)
# CG box (±X/±Y)
R(W / 2 - 20, W / 2 - 20, 40, 40, facecolor="none", edgecolor=COLORS["accent_3"], lw=1.2, ls="--")
ax2.plot(OX + W / 2, OZ + W / 2, marker="+", ms=9, color=COLORS["accent_3"], mew=1.2)
ax2.text(OX + W / 2, OZ + W / 2 - 23, "CG box\n±20 mm", fontsize=FS, color=COLORS["accent_3"],
         ha="center", va="top", linespacing=1.05)
# dimensions
dim(ax2, (OX, OZ + W + 20), (OX + W, OZ + W + 20), "100", offset=7)
dim(ax2, (OX - 20, OZ), (OX - 20, OZ + W), "100", rot=90, offset=-7)
dim(ax2, (OX + W - RAIL, OZ - 20), (OX + W, OZ - 20), "8.5", offset=-8)
dim(ax2, (OX + W + 20, OZ + W - RAIL), (OX + W + 20, OZ + W), "8.5", rot=90, offset=8)
ax2.annotate("6.5 mm", xy=(OX + W + PROT, OZ + W / 2), xytext=(OX + W + 12, OZ + W / 2 - 22),
             fontsize=FS, color=COLORS["accent_2"], ha="left", va="center",
             arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_2"], lw=0.9, mutation_scale=9))
ax2.text(OX + W / 2 - 10, OZ - 38, "rails slide in the deployer guide channels;\nno protrusion beyond "
         "the rail envelope\nexcept the 6.5 mm allowance\nbetween the rails", fontsize=FS, ha="center",
         va="top", color=COLORS["ink"], style="italic", linespacing=1.1)
ax2.text(OX + W / 2, OZ + 84, "PC/104 stack\ninside", fontsize=FS, color=COLORS["grey"], ha="center",
         va="center", linespacing=1.05)
ax2.text(OX + W / 2, OZ + W + 38, "End view (X–Y), 1U cross-section", fontsize=9.5,
         fontweight="semibold", ha="center", va="bottom")

save(fig, Path(__file__).stem, pad=0.05)
