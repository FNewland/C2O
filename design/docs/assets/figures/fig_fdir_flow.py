"""FDIR decision flow (Chapter 18 §18.3.3): a detected fault is either isolated and
recovered on board (Levels 1-2) or, if it cannot be isolated or the recovery fails,
sends the spacecraft to Safe mode (Level 3) to wait for ground diagnosis (Level 4).
Replaces the monospace text diagram of earlier editions."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon
from oer_style import apply_style, COLORS, save

apply_style()
# Data units = inches, drawn at 4.8 in wide for the 4.42 in print column
# (8.5 pt here prints at about 7.8 pt).
FS = 8.5
W, H = 4.8, 5.75
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_axis_off()
ax.grid(False)

INK = COLORS["ink"]
NOM = COLORS["accent"]
FAULT = COLORS["accent_2"]
GND = COLORS["accent_3"]
GREY = COLORS["grey"]


def box(x, y, w, h, title, sub, color, fill="#ffffff"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.0,rounding_size=0.07",
                                facecolor=fill, edgecolor=color, lw=1.5, zorder=3))
    if sub:
        ax.text(x, y + h / 2 - 0.07, title, ha="center", va="top", fontsize=9,
                fontweight="bold", color=color, zorder=4)
        ax.text(x, y - h / 2 + 0.07, sub, ha="center", va="bottom", fontsize=FS,
                color=GREY, zorder=4, linespacing=1.1)
    else:
        ax.text(x, y, title, ha="center", va="center", fontsize=9,
                fontweight="bold", color=color, zorder=4)
    return (x - w / 2, x + w / 2, y - h / 2, y + h / 2)


def diamond(x, y, hw, hh, text, color=INK):
    ax.add_patch(Polygon([(x - hw, y), (x, y + hh), (x + hw, y), (x, y - hh)], closed=True,
                         facecolor=COLORS["band"], edgecolor=color, lw=1.4, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=FS, color=INK, zorder=4,
            linespacing=1.05)


def path(points, color=INK, lw=1.3, ls="-"):
    for p0, p1 in zip(points[:-2], points[1:-1]):
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=lw, ls=ls, zorder=2,
                solid_capstyle="butt")
    ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>", mutation_scale=10,
                                 color=color, lw=lw, linestyle=ls, zorder=2, shrinkA=0, shrinkB=0))


def label(x, y, s, color=INK, ha="center", va="center", **kw):
    ax.text(x, y, s, fontsize=FS, color=color, ha=ha, va=va, zorder=5, linespacing=1.05,
            bbox=dict(boxstyle="square,pad=0.03", facecolor="white", edgecolor="none"), **kw)


L, R, B, T = 0, 1, 2, 3
XL, XC, XR = 1.14, 2.4, 3.66

top = box(XC, 5.4, 2.4, 0.42, "NOMINAL OPERATIONS", None, NOM)
D1Y, D1W, D1H = 4.2, 0.78, 0.42
diamond(XC, D1Y, D1W, D1H, "fault\nisolated?")
path([(XC, top[B]), (XC, D1Y + D1H)])
label(XC + 0.08, 4.88, "fault detected by on-board\nmonitoring (Levels 2–3)", ha="left")

iso = box(XL, 3.05, 2.12, 0.66, "ISOLATE AND RECONFIGURE",
          "faulty unit off, backup unit\nor fallback mode (Levels 1–2)", NOM)
safe = box(XR, 3.05, 2.12, 0.66, "SAFE MODE (LEVEL 3)",
           "loads shed, Sun-pointing,\nbeacon, fault logged", FAULT, fill=COLORS["band_2"])
path([(XC - D1W, D1Y), (XL, D1Y), (XL, iso[T])])
label(1.6, D1Y + 0.13, "yes", va="bottom")
path([(XC + D1W, D1Y), (XR, D1Y), (XR, safe[T])], color=FAULT)
label(XC + D1W + 0.08, D1Y + 0.06, "no:\ncannot isolate", color=FAULT, ha="left", va="bottom")

D2Y, D2W, D2H = 1.85, 0.72, 0.4
diamond(XL, D2Y, D2W, D2H, "recovered?")
path([(XL, iso[B]), (XL, D2Y + D2H)])
# recovery failed -> Safe (elbow through the gap between the columns)
XG = 2.4
path([(XL + D2W, D2Y), (XG, D2Y), (XG, 3.05), (safe[L], 3.05)], color=FAULT)
label(XL + D2W + 0.05, D2Y + 0.12, "no", color=FAULT, ha="left", va="bottom")

gnd = box(XR, 1.75, 2.12, 0.66, "GROUND (LEVEL 4)",
          "read the FDIR log, diagnose,\nclear or inhibit the cause", GND)
path([(XR, safe[B]), (XR, gnd[T])], color=FAULT)
label(XR - 0.08, 2.4, "wait for the\nnext pass", color=FAULT, ha="right")

end = box(XC, 0.45, 2.4, 0.42, "RETURN TO NOMINAL", None, NOM)
path([(XL, D2Y - D2H), (XL, 0.45), (end[L], 0.45)])
label(XL + 0.06, 1.12, "yes", ha="left")
path([(XR, gnd[B]), (XR, 0.45), (end[R], 0.45)], color=GND, ls="--", lw=1.4)
label(XR + 0.06, 1.0, "ground command\nonly (card CTG-12)", color=GND, ha="left")

save(fig, Path(__file__).stem, pad=0.05)
