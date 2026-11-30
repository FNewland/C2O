"""FDIR hierarchy (Chapter 18 §18.3.2) as a layered pyramid: Level 0 hardware
watchdog at the base up to Level 4 ground at the apex, with detection means,
response and latency per layer, an "escalate if not cleared" arrow upward and a
"ground override" arrow downward through all layers."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch
from oer_style import apply_style, COLORS, save

apply_style()
levels = [  # bottom → top
    ("Level 0", "Hardware", "built-in watchdog", "component reset", "milliseconds",
     "processor watchdog timer", COLORS["accent_6"]),
    ("Level 1", "Unit", "unit-level monitoring", "unit reconfiguration", "seconds",
     "EPS over-current trip", COLORS["accent_3"]),
    ("Level 2", "Subsystem", "subsystem health check", "subsystem fallback mode", "seconds to minutes",
     "switch to backup star tracker", COLORS["accent_5"]),
    ("Level 3", "System", "system-level anomaly detection", "mode change: enter Safe", "minutes",
     "transition to safe mode", COLORS["accent_2"]),
    ("Level 4", "Ground", "human-in-the-loop diagnosis", "ground-command recovery", "hours to days",
     "anomaly investigation and patch", COLORS["accent_4"]),
]

# pyramid geometry (data units = inches, sized for the 4.42 in print column;
# level names 9 pt, all other text 8.5 pt)
FS = 8.5
W = 5.3
xc, ybot, ytop = 1.17, 0.42, 4.35
hw_bot, hw_top = 0.76, 0.36
H = ytop + 0.36
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_axis_off()
ax.grid(False)

n = len(levels)
hts = (ytop - ybot) / n
xa = 2.52                    # text column
dy = 0.135                   # line pitch of the four text lines
for i, (lvl, name, det, resp, lat, ex, c) in enumerate(levels):
    y0, y1 = ybot + i * hts, ybot + (i + 1) * hts
    w0 = hw_bot - (hw_bot - hw_top) * (i / n)
    w1 = hw_bot - (hw_bot - hw_top) * ((i + 1) / n)
    ax.add_patch(Polygon([(xc - w0, y0), (xc + w0, y0), (xc + w1, y1), (xc - w1, y1)], closed=True,
                         facecolor=c, edgecolor="white", lw=1.5, zorder=3, alpha=0.95))
    ym = (y0 + y1) / 2
    ax.text(xc, ym + 0.09, lvl, ha="center", va="center", fontsize=9, fontweight="bold",
            color="white", zorder=4)
    ax.text(xc, ym - 0.1, name, ha="center", va="center", fontsize=9, color="white", zorder=4)
    # annotation block to the right
    ax.plot([xc + (w0 + w1) / 2 + 0.03, xa - 0.06], [ym, ym], color=c, lw=0.8, ls=":", zorder=2)
    ax.text(xa, ym + 1.5 * dy, f"Detection: {det}", fontsize=FS, va="center", ha="left", color=COLORS["ink"])
    ax.text(xa, ym + 0.5 * dy, f"Response: {resp}", fontsize=FS, va="center", ha="left", color=COLORS["ink"])
    ax.text(xa, ym - 0.5 * dy, f"Latency: {lat}", fontsize=FS, va="center", ha="left", color=c,
            fontweight="bold")
    ax.text(xa, ym - 1.5 * dy, f"e.g. {ex}", fontsize=FS, va="center", ha="left",
            color=COLORS["grey"], style="italic")

# column header
ax.text(xa, H - 0.04, "What each layer does", fontsize=9, fontweight="bold", va="top")
ax.text(xc, H - 0.04, "FDIR layer", fontsize=9, fontweight="bold", va="top", ha="center")

# escalation arrow (left, upward)
xe = 0.27
ax.add_patch(FancyArrowPatch((xe, ybot + 0.05), (xe, ytop - 0.05),
                             arrowstyle="-|>", mutation_scale=12, color=COLORS["accent_2"], lw=1.8,
                             zorder=2, shrinkA=0, shrinkB=0))
ax.text(xe - 0.06, (ybot + ytop) / 2, "escalate if the fault is not cleared", rotation=90,
        ha="right", va="center", fontsize=FS, color=COLORS["accent_2"], fontweight="bold")

# ground-override arrow (right of pyramid, downward)
xo = xc + hw_bot + 0.08
ax.add_patch(FancyArrowPatch((xo, ytop - 0.05), (xo, ybot + 0.05), arrowstyle="-|>", mutation_scale=12,
                             color=COLORS["accent_4"], lw=1.8, zorder=2, shrinkA=0, shrinkB=0,
                             linestyle="--"))
ax.text(xo + 0.05, (ybot + ytop) / 2, "ground override: every autonomous action is\nvisible in telemetry and reversible by command",
        rotation=90, ha="left", va="center", fontsize=FS, color=COLORS["accent_4"], linespacing=1.1,
        zorder=5, bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))

ax.text(0.02, 0.02, "faults enter at the lowest layer that can detect them;\nthe ground is the top level",
        ha="left", va="bottom", fontsize=FS, style="italic", color=COLORS["grey"], linespacing=1.1)

save(fig, Path(__file__).stem, pad=0.05)
