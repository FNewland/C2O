#!/usr/bin/env python3
"""Fig 15.2 -- EOSAT-1/AIS payload modes (E7) and transitions (schematic)."""
import p2style as S
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

S.apply()
fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.set_xlim(0, 11.2); ax.set_ylim(0, 6.4); ax.axis("off")
B = {"OFF": (0.2, 2.4), "STANDBY": (4.0, 2.4), "RECEIVE": (8.6, 2.4), "CAPTURE": (8.6, 4.5), "CALIBRATE": (4.0, 0.2)}
W, H = 2.4, 1.1
txt = {"OFF": "OFF\nline rf_payload off", "STANDBY": "STANDBY\nSDR booted, ~0.94 W", "RECEIVE": "RECEIVE\ndecode, store, 3.5 W",
       "CAPTURE": "CAPTURE\nRECEIVE + IQ snapshot", "CALIBRATE": "CALIBRATE\nnoise source on"}
for k, (x, y) in B.items():
    fc = S.COL["band2"] if k == "OFF" else S.COL["band"]
    ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=S.COL["ink"], lw=0.9))
    ax.text(x + W / 2, y + H / 2, txt[k], ha="center", va="center", fontsize=7.4)

def arr(a, b, lab, dy=0.0, rad=0.0, lx=0.0, ly=0.0):
    (xa, ya), (xb, yb) = B[a], B[b]
    p0 = (xa + W / 2, ya + H / 2 + dy); p1 = (xb + W / 2, yb + H / 2 + dy)
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="->", lw=0.9, shrinkA=38, shrinkB=38,
                connectionstyle=f"arc3,rad={rad}"))
    ax.text((p0[0] + p1[0]) / 2 + lx, (p0[1] + p1[1]) / 2 + ly, lab, fontsize=6.6, ha="center", color=S.COL["blue"])

def harr(a, b, lab, y_off, ly):
    (xa, ya), (xb, yb) = B[a], B[b]
    y = ya + H / 2 + y_off
    x0, x1 = (xa + W, xb) if xb > xa else (xa, xb + W)
    ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle="->", lw=0.9))
    ax.text((x0 + x1) / 2, y + ly, lab, fontsize=6.6, ha="center", color=S.COL["blue"])

def varr(a, b, lab, x_off, lx):
    (xa, ya), (xb, yb) = B[a], B[b]
    x = xa + W / 2 + x_off
    y0, y1 = (ya + H, yb) if yb > ya else (ya, yb + H)
    ax.annotate("", xy=(x, y1), xytext=(x, y0), arrowprops=dict(arrowstyle="->", lw=0.9))
    ax.text(x + lx, (y0 + y1) / 2, lab, fontsize=6.6, ha="left" if lx > 0 else "right", va="center", color=S.COL["blue"])

harr("OFF", "STANDBY", "line on, boot,\nself-test", 0.25, 0.12)
harr("STANDBY", "OFF", "line off,\nload shed", -0.25, -0.5)
harr("STANDBY", "RECEIVE", "region entry (time-tagged)", 0.25, 0.12)
harr("RECEIVE", "STANDBY", "region exit or fault", -0.25, -0.32)
varr("RECEIVE", "CAPTURE", "capture window", -0.4, -0.1)
varr("CAPTURE", "RECEIVE", "automatic at end", 0.4, 0.1)
varr("STANDBY", "CALIBRATE", "calibration", -0.4, -0.1)
varr("CALIBRATE", "STANDBY", "automatic at end", 0.4, 0.1)
ax.text(0.2, 6.0, "Any mode → OFF on load shed (rf_payload first in the shed order, E1) or on payload overcurrent",
        fontsize=7.0, color=S.COL["orange"])
fig.tight_layout()
S.save(fig, "fig_P2_15_1_modes")
