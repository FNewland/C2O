"""Requirement hierarchy tree for the 3U EO CubeSat (Ch 5 §5.4.1, Figure 5.1).

The requirement IDs and texts follow the §5.6.1 worked example: stakeholder
need → mission requirement MR-001 → system requirements (SR-PL-001,
SR-AOCS-001, SR-LINK-001; SR-PWR-001 omitted for clarity) → subsystem
requirements (SSR-PL-001a, SSR-AOCS-001a, SSR-LINK-001a) → component level,
with the level names of §5.4.2.

Drawn on an inch grid at the book's print width (≈ 5.3 in → 4.42 in): body text
8.5 pt, headings 9 pt, so the smallest printed text is ≈ 7 pt.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from oer_style import apply_style, COLORS, save

apply_style()

W_FIG, H_FIG = 5.3, 6.48
fig = plt.figure(figsize=(W_FIG, H_FIG))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_FIG)
ax.set_ylim(0, H_FIG)
ax.axis("off")

GREY = COLORS["grey"]
FS_HEAD, FS_BODY, FS_LEVEL = 9, 8.5, 9.5
PAD = 0.03                      # FancyBboxPatch pad (in)


def node(x, top, w, h, head, body, col, filled=True, dashed=False):
    """Box with its top edge at `top`; heading line then body text, both left-aligned."""
    ax.add_patch(FancyBboxPatch((x + PAD, top - h + PAD), w - 2 * PAD, h - 2 * PAD,
                                boxstyle=f"round,pad={PAD}",
                                facecolor=col if filled else "white", edgecolor=col,
                                linewidth=1.2, linestyle="--" if dashed else "-", zorder=2))
    tc = "white" if filled else COLORS["ink"]
    ax.text(x + 0.09, top - 0.15, head, ha="left", va="center", fontsize=FS_HEAD,
            fontweight="bold", color=tc, zorder=3)
    ax.text(x + 0.09, top - 0.29, body, ha="left", va="top", fontsize=FS_BODY,
            color=tc, linespacing=1.2, zorder=3)


def arrow(x, y0, y1):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.1, mutation_scale=8,
                                shrinkA=0, shrinkB=0))


def level(y, text, verb, vx):
    """Level name at the left of the gap above a row; connector verb beside an arrow."""
    ax.text(0.02, y, text, ha="left", va="center", fontsize=FS_LEVEL, color=GREY,
            fontweight="bold")
    ax.text(vx + 0.07, y, verb, ha="left", va="center", fontsize=FS_BODY,
            style="italic", color=GREY)


CX = W_FIG / 2
BW, GAP = 1.70, 0.10
XS = [0.0, BW + GAP, 2 * (BW + GAP)]
COLS = [x + BW / 2 for x in XS]
DROP = [x + BW - 0.2 for x in XS]   # vertical links kept clear of the level names on the left

# stakeholder need
top = H_FIG - 0.02
node(0.75, top, 3.8, 0.66, "Stakeholder need",
     "“Monitor crop health across the Canadian\nprairies with weekly updates”", COLORS["ink"])
y = top - 0.66

# mission requirement
level(y - 0.2, "Mission level", "derives", CX)
arrow(CX, y, y - 0.4)
top = y - 0.4
node(0.0, top, W_FIG, 0.74, "MR-001",
     "The system shall provide NDVI-capable imagery with GSD ≤ 10 m\n"
     "and revisit ≤ 7 days over 49–54° N, 100–115° W", COLORS["accent"])
y = top - 0.74

# system requirements
level(y - 0.2, "System level", "decomposes into", CX)
ybar = y - 0.3
ax.plot([CX, CX], [y, ybar], color=GREY, lw=1.1, zorder=1)
ax.plot([COLS[0], COLS[2]], [ybar, ybar], color=GREY, lw=1.1, zorder=1)
top = y - 0.4
for c in COLS:
    arrow(c, ybar, top)
H_SR = 1.18
sr_txt = [
    ("SR-PL-001", "The payload shall\nacquire imagery in at\nleast RED (630–690 nm)\nand NIR (760–900 nm)\nbands"),
    ("SR-AOCS-001", "The AOCS shall\nprovide pointing\naccuracy ≤ 0.5° (3σ)\nduring imaging"),
    ("SR-LINK-001", "The comms system\nshall downlink\n≥ 2 GB per day to a\nCanadian ground\nstation"),
]
for x, (h, b) in zip(XS, sr_txt):
    node(x, top, BW, H_SR, h, b, COLORS["accent_3"])
y = top - H_SR

# subsystem requirements
level(y - 0.2, "Subsystem level", "derives", DROP[1])
top = y - 0.4
H_SSR = 1.0
ssr_txt = [
    ("SSR-PL-001a", "The imager shall\ncarry band-pass\nfilters 630–690 and\n760–900 nm"),
    ("SSR-AOCS-001a", "The star tracker\nshall provide ≤ 30\narcsec attitude\nknowledge"),
    ("SSR-LINK-001a", "The X-band\ntransmitter shall\nprovide ≥ 2 W RF\noutput power"),
]
for x, c, (h, b) in zip(XS, DROP, ssr_txt):
    arrow(c, y, top)
    node(x, top, BW, H_SSR, h, b, COLORS["accent_2"])
y = top - H_SSR

# component level (dashed, illustrative)
level(y - 0.2, "Component level", "allocates to", DROP[1])
top = y - 0.4
H_C = 0.86
comp_txt = [
    "optics, detector,\nbaffle specifications",
    "star-tracker head,\nIMU, wheel\nspecifications",
    "transmitter,\nantenna, cable-loss\nspecifications",
]
for x, c, b in zip(XS, DROP, comp_txt):
    arrow(c, y, top)
    node(x, top, BW, H_C, "Components", b, GREY, filled=False, dashed=True)
y = top - H_C

ax.text(CX, y - 0.1, "Every requirement traces up to its parent and down to its\n"
        "children (§5.4.3). SR-PWR-001 (power margin) not shown.",
        ha="center", va="top", fontsize=8.5, style="italic", color=GREY, linespacing=1.2)
save(fig, Path(__file__).stem, pad=0.05)
