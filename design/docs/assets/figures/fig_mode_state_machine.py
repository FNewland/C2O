"""EOSat-3U mode-transition state machine (Chapter 18 §18.2.2): Detumble, Nominal
(standby), Imaging, Downlink, Eclipse and Safe, with the transition conditions.
Safe is reachable from every state by a fault and is left only by ground command."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from oer_style import apply_style, COLORS, save

apply_style()
# Data units = inches, sized for the 4.42 in print column (state names 9.5 pt,
# all other text 8.5 pt).  Diamond layout: Nominal above Eclipse, Imaging and
# Downlink either side; the Detumble and Nominal fault paths share the right rail.
FS = 8.5
W, H = 5.3, 6.15
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_axis_off()
ax.grid(False)

FAULT = COLORS["accent_2"]
GND = COLORS["accent_3"]
INK = COLORS["ink"]

states = {   # name: (x centre, y centre, w, h, colour, description)
    "Detumble": (2.65, 5.5, 1.6, 0.55, COLORS["accent_4"], "magnetorquers only"),
    "Nominal": (2.65, 4.3, 1.4, 0.7, COLORS["accent"], "standby,\nSun-pointing, 5.0 W"),
    "Imaging": (1.175, 3.05, 1.35, 0.6, COLORS["accent"], "fine pointing, 13.5 W"),
    "Eclipse": (2.65, 1.8, 1.55, 0.6, COLORS["accent_6"], "reduced ops, 4.5 W"),
    "Downlink": (4.125, 3.05, 1.35, 0.6, COLORS["accent"], "S-band, 10.0 W"),
}
box = {}
for name, (x, y, w, h, c, sub) in states.items():
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.0,rounding_size=0.07",
                                facecolor="#ffffff", edgecolor=c, lw=1.5, zorder=3))
    ax.text(x, y + h / 2 - 0.07, name.upper(), ha="center", va="top",
            fontsize=9.5, fontweight="bold", color=c, zorder=4)
    ax.text(x, y - h / 2 + 0.08, sub, ha="center", va="bottom", fontsize=FS, color=COLORS["grey"],
            zorder=4, linespacing=1.1)
    box[name] = (x - w / 2, x + w / 2, y - h / 2, y + h / 2)  # left, right, bottom, top

# Safe mode bar
sx0, sx1, sy0, sy1 = 0.45, 5.08, 0.25, 0.92
ax.add_patch(FancyBboxPatch((sx0, sy0), sx1 - sx0, sy1 - sy0, boxstyle="round,pad=0.0,rounding_size=0.07",
                            facecolor=COLORS["band_2"], edgecolor=FAULT, lw=1.7, zorder=3))
ax.text(2.65, sy1 - 0.07, "SAFE MODE", ha="center", va="top", fontsize=9.5, fontweight="bold",
        color=FAULT, zorder=4)
ax.text(2.65, sy0 + 0.07, "survival only, magnetic Sun-pointing, beacon, 4.0 W —\n"
        "holds until the ground intervenes",
        ha="center", va="bottom", fontsize=FS, color=COLORS["grey"], zorder=4, linespacing=1.1)
sym = (sy0 + sy1) / 2


def path(points, color=INK, lw=1.3, ls="-", head=True):
    """Polyline through `points`, arrowhead on the last segment."""
    for p0, p1 in zip(points[:-2], points[1:-1]):
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=lw, ls=ls, zorder=2,
                solid_capstyle="butt")
    ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>" if head else "-",
                                 mutation_scale=10, color=color, lw=lw, linestyle=ls, zorder=2,
                                 shrinkA=0, shrinkB=0))


def label(x, y, s, color=INK, ha="center", va="center", **kw):
    ax.text(x, y, s, fontsize=FS, color=color, ha=ha, va=va, zorder=5, linespacing=1.05,
            bbox=dict(boxstyle="square,pad=0.03", facecolor="white", edgecolor="none"), **kw)


L, R, B, T = 0, 1, 2, 3
# separation → Detumble
path([(2.65, H - 0.02), (2.65, box["Detumble"][T])])
label(2.75, H - 0.17, "separation from deployer", ha="left")
# Detumble → Nominal
path([(2.65, box["Detumble"][B]), (2.65, box["Nominal"][T])])
label(2.58, 4.95, "angular rate < threshold", ha="right")

# Nominal ↔ Imaging (nested elbows on the left)
nl = box["Nominal"][L]
path([(nl, 4.45), (0.9, 4.45), (0.9, box["Imaging"][T])])
label(0.42, 4.53, "schedule, SoC > limit", ha="left", va="bottom")
path([(1.4, box["Imaging"][T]), (1.4, 4.08), (nl, 4.08)])
label(1.47, 3.84, "complete", ha="left")

# Nominal ↔ Downlink (nested elbows on the right)
nr = box["Nominal"][R]
path([(nr, 4.45), (4.4, 4.45), (4.4, box["Downlink"][T])])
label(3.45, 4.53, "station in view,\nlink up", ha="left", va="bottom")
path([(3.9, box["Downlink"][T]), (3.9, 4.08), (nr, 4.08)])
label(3.84, 3.84, "complete / LOS", ha="right")

# Nominal ↔ Eclipse
path([(2.55, box["Nominal"][B]), (2.55, box["Eclipse"][T])])
path([(2.75, box["Eclipse"][T]), (2.75, box["Nominal"][B])])
label(2.49, 3.52, "Sun not\nin view", ha="right")
label(2.81, 3.52, "Sun in\nview", ha="left")

# Imaging / Downlink → Eclipse
path([(1.4, box["Imaging"][B]), (box["Eclipse"][L], 1.95)])
path([(3.9, box["Downlink"][B]), (box["Eclipse"][R], 1.95)])
label(1.2, 2.15, "Sun not\nin view")
label(4.1, 2.15, "Sun not\nin view")

# faults → Safe
path([(0.7, box["Imaging"][B]), (0.7, sy1)], color=FAULT)
label(0.76, 1.25, "fault", color=FAULT, ha="left")
path([(2.65, box["Eclipse"][B]), (2.65, sy1)], color=FAULT)
label(2.71, 1.22, "fault", color=FAULT, ha="left")
path([(4.6, box["Downlink"][B]), (4.6, sy1)], color=FAULT)
label(4.54, 1.25, "fault", color=FAULT, ha="right")
# Detumble and Nominal faults: right-hand rail
XF = 5.2
path([(box["Detumble"][R], 5.5), (XF, 5.5), (XF, sym), (sx1, sym)], color=FAULT)
path([(3.05, box["Nominal"][T]), (3.05, 4.97), (XF, 4.97)], color=FAULT, head=False)
label(XF - 0.06, 3.3, "fault", color=FAULT, ha="right", rotation=90)

# Safe → Nominal: ground command only (inside the fault rail, into the top of Nominal)
XG = 4.98
path([(XG, sy1), (XG, 4.86), (3.25, 4.86), (3.25, box["Nominal"][T])], color=GND, ls="--", lw=1.4)
label(XG - 0.06, 1.86, "ground command only", color=GND, ha="right", rotation=90)
# Safe → Detumble: rate limit exceeded (left rail)
XR = 0.18
path([(sx0, sym + 0.15), (XR, sym + 0.15), (XR, 5.5), (box["Detumble"][L], 5.5)],
     color=COLORS["accent_4"], ls="--", lw=1.2)
label(XR + 0.06, 2.2, "rate limit exceeded", color=COLORS["accent_4"], ha="left", rotation=90)

save(fig, Path(__file__).stem, pad=0.05)
