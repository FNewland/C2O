#!/usr/bin/env python3
"""Fig. 8.1 -- block diagrams: DET with shunt regulator; series MPPT onto a battery-clamped bus;
regulated bus with BCR/BDR. Schematic."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8.5, "figure.facecolor": "white"})
INK, BAND = "#1f1f1f", "#e8eef5"


def box(ax, x, y, w, h, t, fc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fc, ec=INK, lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8)


def line(ax, x0, y0, x1, y1, arrow=True):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="->" if arrow else "-", lw=1, color=INK))


fig, axs = plt.subplots(3, 1, figsize=(8.4, 6.6))
titles = ["(a) Direct energy transfer: array on the bus, shunt removes the surplus",
          "(b) Series MPPT onto a battery-clamped bus (EOSAT-1, Chapter 8 proposal)",
          "(c) Regulated bus: MPPT or S3R, battery charge (BCR) and discharge (BDR) regulators"]
for ax, ti in zip(axs, titles):
    ax.set_xlim(0, 12); ax.set_ylim(0, 2.4); ax.axis("off"); ax.set_title(ti, fontsize=9, loc="left")
a = axs[0]
box(a, 0.2, 0.7, 1.8, 1.0, "Array strings\n(16 cells)", BAND)
line(a, 2.0, 1.2, 3.0, 1.2); box(a, 3.0, 0.8, 1.4, 0.8, "blocking\ndiodes")
line(a, 4.4, 1.2, 6.0, 1.2, False); a.plot([6.0, 6.0], [0.3, 2.1], color=INK, lw=2.5); a.text(6.0, 2.2, "bus", ha="center")
box(a, 4.5, 0.05, 1.3, 0.6, "shunt"); line(a, 5.15, 1.2, 5.15, 0.65)
line(a, 6.0, 1.6, 7.2, 1.6); box(a, 7.2, 1.3, 1.8, 0.6, "battery (clamps bus)", BAND)
line(a, 6.0, 0.7, 7.2, 0.7); box(a, 7.2, 0.4, 1.8, 0.6, "users (POL)")
a.text(9.4, 1.2, "bus = battery voltage\narray off its MPP\nsimple, few parts", fontsize=7.8, va="center")
b = axs[1]
box(b, 0.2, 0.7, 1.8, 1.0, "Array strings\n(18 cells)", BAND)
line(b, 2.0, 1.2, 3.0, 1.2); box(b, 3.0, 0.7, 1.8, 1.0, "buck MPPT\nper channel\n(η ≈ 0.97)")
line(b, 4.8, 1.2, 6.0, 1.2, False); b.plot([6.0, 6.0], [0.3, 2.1], color=INK, lw=2.5); b.text(6.0, 2.2, "bus", ha="center")
line(b, 6.0, 1.6, 7.2, 1.6); box(b, 7.2, 1.3, 1.8, 0.6, "battery 24–33.6 V", BAND)
line(b, 6.0, 0.7, 7.2, 0.7); box(b, 7.2, 0.4, 1.8, 0.6, "users (POL)")
b.text(9.4, 1.2, "array at its MPP\nbus = battery voltage\nconverter in series", fontsize=7.8, va="center")
c = axs[2]
box(c, 0.2, 0.7, 1.8, 1.0, "Array", BAND)
line(c, 2.0, 1.2, 3.0, 1.2); box(c, 3.0, 0.8, 1.6, 0.8, "MPPT / S3R")
line(c, 4.6, 1.2, 6.0, 1.2, False); c.plot([6.0, 6.0], [0.3, 2.1], color=INK, lw=2.5); c.text(6.0, 2.2, "28 V ± 1 %", ha="center")
line(c, 6.0, 1.75, 7.0, 1.75); box(c, 7.0, 1.5, 1.0, 0.5, "BCR")
line(c, 8.0, 1.75, 8.6, 1.75); box(c, 8.6, 1.0, 1.4, 1.0, "battery", BAND)
box(c, 7.0, 0.95, 1.0, 0.5, "BDR"); line(c, 8.6, 1.2, 8.0, 1.2); line(c, 7.0, 1.2, 6.0, 1.2)
line(c, 6.0, 0.55, 7.0, 0.55); box(c, 7.0, 0.3, 1.4, 0.5, "users")
c.text(10.2, 1.2, "bus fixed\nby regulators\nmost parts", fontsize=7.8, va="center")
fig.tight_layout(); fig.savefig(VOL / "figures/out/fig_s3_08_1_blocks.png", dpi=200, bbox_inches="tight")
