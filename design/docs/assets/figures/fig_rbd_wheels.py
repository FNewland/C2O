"""Reliability block diagrams for the reaction-wheel example of Chapter 15 §15.4.6:
three wheels in series (R = 0.98 each) versus four wheels in a 3-of-4 voting block."""
from math import comb
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from oer_style import apply_style, COLORS, save

apply_style()
R = 0.98
R_series = R ** 3
R_3of4 = sum(comb(4, i) * R ** i * (1 - R) ** (4 - i) for i in range(3, 5))

fig = plt.figure(figsize=(5.0, 5.6))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 60)
ax.set_ylim(0, 67)
ax.set_axis_off()
ax.grid(False)

BW, BH = 10.5, 6.2


def block(x, y, label, sub, color=COLORS["accent"]):
    ax.add_patch(FancyBboxPatch((x - BW / 2, y - BH / 2), BW, BH, boxstyle="round,pad=0.02,rounding_size=0.8",
                                facecolor="#ffffff", edgecolor=color, lw=1.5, zorder=3))
    ax.text(x, y + 1.15, label, ha="center", va="center", fontsize=9, fontweight="bold", zorder=4)
    ax.text(x, y - 1.55, sub, ha="center", va="center", fontsize=9, color=COLORS["grey"], zorder=4)


def wire(p0, p1, arrow=False, color=COLORS["ink"]):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>" if arrow else "-", mutation_scale=10,
                                 color=color, lw=1.2, zorder=2, shrinkA=0, shrinkB=0))


def node(x, y):
    ax.add_patch(Circle((x, y), 0.6, facecolor=COLORS["ink"], edgecolor="none", zorder=4))


# ---------------- Configuration A: series (top) ----------------
yA = 54
xs = [15, 30, 45]
ax.text(30, 65, "A: three wheels in series", ha="center", va="center",
        fontsize=10, fontweight="bold")
ax.text(30, 62, "all three must work", ha="center", va="center", fontsize=9,
        color=COLORS["grey"], style="italic")
wire((4, yA), (xs[0] - BW / 2, yA))
for k, x in enumerate(xs):
    block(x, yA, f"Wheel {k + 1}", f"R = {R:.2f}")
    if k < 2:
        wire((x + BW / 2, yA), (xs[k + 1] - BW / 2, yA))
wire((xs[-1] + BW / 2, yA), (57, yA), arrow=True)
node(4, yA)
ax.text(30, 47, r"$R_{\rm system} = R^3 = 0.98^3 = $" + f"{R_series:.3f}", ha="center", va="center",
        fontsize=10, color=COLORS["accent"])
ax.text(30, 44, "one wheel failure ends 3-axis control", ha="center", va="center", fontsize=9,
        color=COLORS["grey"], style="italic")

# divider
ax.plot([3, 57], [41.2, 41.2], color=COLORS["grey_light"], lw=0.8, ls="--")

# ---------------- Configuration B: 3-of-4 (bottom) ----------------
x0 = 12                  # input bus x
xb = 25                  # block centre x
ax.text(30, 38.5, "B: four wheels, 3-of-4 voting", ha="center", va="center",
        fontsize=10, fontweight="bold")
ax.text(30, 35.5, "any three of the four must work (k-of-n)", ha="center", va="center",
        fontsize=9, color=COLORS["grey"], style="italic")
ys = [30.5, 23.5, 16.5, 9.5]
wire((x0, ys[-1]), (x0, ys[0]))
yin = (ys[1] + ys[2]) / 2
wire((4, yin), (x0, yin))
node(4, yin)
gx, gy = 45, yin
for k, y in enumerate(ys):
    wire((x0, y), (xb - BW / 2, y))
    block(xb, y, f"Wheel {k + 1}", f"R = {R:.2f}", color=COLORS["accent_3"])
    wire((xb + BW / 2, y), (gx - 4, y))
ax.add_patch(FancyBboxPatch((gx - 4, ys[-1] - 3), 8, ys[0] - ys[-1] + 6,
                            boxstyle="round,pad=0.02,rounding_size=1.0",
                            facecolor=COLORS["band"], edgecolor=COLORS["accent_3"], lw=1.5, zorder=3))
ax.text(gx, gy, "3\nof\n4", ha="center", va="center", fontsize=10, fontweight="bold",
        color=COLORS["accent_3"], zorder=4, linespacing=1.1)
wire((gx + 4, gy), (57, gy), arrow=True)
ax.text(30, 3.6, r"$R_{\rm system} = R^4 + 4R^3(1-R) = $" + f"{R_3of4:.4f} ≈ {R_3of4:.3f}",
        ha="center", va="center", fontsize=10, color=COLORS["accent_3"])
ax.text(30, 0.9, "one wheel may fail: any three span all three axes (Chapter 10 §10.3)",
        ha="center", va="center", fontsize=8.5, color=COLORS["grey"], style="italic")

print(f"R_series={R_series:.4f}  R_3of4={R_3of4:.4f}")
save(fig, Path(__file__).stem)
