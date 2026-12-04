#!/usr/bin/env python3
"""Fig. 5.1 -- EOSAT-1 array hierarchy: cell -> string -> wing/face -> MPPT channel.
Schematic; numbers from analysis/out/ch05_string_design.json (EXT-S3-03, EXT-S3-10)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "figure.facecolor": "white"})
d = json.loads((VOL / "analysis/out/ch05_string_design.json").read_text())["numbers"]
INK, BLUE, ORANGE, GREEN, BAND = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#e8eef5"


def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK)


def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=0.9, color=INK))


fig, ax = plt.subplots(figsize=(9.2, 4.8))
ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
# cell
box(ax, 0.2, 5.4, 2.0, 1.2, "Cell 3G30-Adv\n30.18 cm$^2$\n2.411 V, 0.504 A\n(BOL, 28 °C)")
arrow(ax, 2.2, 6.0, 2.8, 6.0)
box(ax, 2.8, 5.4, 2.4, 1.2, "String\n18 cells in series\n43.4 V BOL 28 °C\n%.1f V hot EOL" % d["str_Vmp_65_EOL"]["value"])
arrow(ax, 5.2, 6.0, 5.8, 6.0)
box(ax, 5.8, 5.4, 2.6, 1.2, "Wing (+Y or −Y)\n2 strings of 18\n+ 3 spare positions\n0.120 m$^2$, 1.07 kg", fc=BAND)
arrow(ax, 8.4, 6.0, 9.0, 6.0)
box(ax, 9.0, 5.4, 2.8, 1.2, "SADA slip ring,\nblocking diode\nper string, to buck\nMPPT channels", fc=BAND)
# body faces
ax.text(0.2, 4.6, "Body faces (cells per face, string length, channel)", fontsize=9, color=INK, weight="bold")
faces = [("+X / −X\n0.060 m$^2$", "19 positions\n1 string of 18", "buck MPPT", BLUE),
         ("+Y / −Y\n0.030 m$^2$", "9 cells\n1 string of 9", "boost MPPT", ORANGE),
         ("+Z (zenith)\n0.018 m$^2$", "5 cells\n1 string of 5", "boost MPPT", ORANGE),
         ("−Z (nadir)", "imager aperture\nand radiator", "no cells", "#6e6e6e")]
for i, (a, b_, c, col) in enumerate(faces):
    y = 3.4 - i * 1.0
    box(ax, 0.2, y, 2.0, 0.8, a)
    box(ax, 2.8, y, 2.4, 0.8, b_)
    box(ax, 5.8, y, 2.6, 0.8, c, ec=col)
    arrow(ax, 2.2, y + 0.4, 2.8, y + 0.4); arrow(ax, 5.2, y + 0.4, 5.8, y + 0.4)
box(ax, 9.0, 1.6, 2.8, 2.6, "Battery-clamped bus\n24.0–33.6 V\n(BPX 8S-1P)\n\ntelemetry groups:\nA = +X, +Y, +Z, +Y wing\nB = −X, −Y, −Z, −Y wing", fc=BAND, fs=8)
for y in (3.8, 2.8, 1.8):
    arrow(ax, 8.4, y, 9.0, min(max(y, 1.8), 4.0))
arrow(ax, 10.4, 5.4, 10.4, 4.2)
fig.savefig(VOL / "figures/out/fig_s3_05_1_layout.png", dpi=200, bbox_inches="tight")
