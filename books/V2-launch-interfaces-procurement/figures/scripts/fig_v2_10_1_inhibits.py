#!/usr/bin/env python3
"""Fig 10.1 -- EOSAT-1 inhibit schematic (X2 with the array-path correction of
V2-DR-12, iodine thruster on the propulsion line). Drawn from the architecture in
analysis/ch10_inhibits.py; no data."""
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
apply_style()

fig, ax = plt.subplots(figsize=(8.6, 5.2))
ax.set_xlim(-1, 100); ax.set_ylim(-9, 62); ax.axis("off")


def box(x, y, w, h, text, fc=COLORS["white"], ec=COLORS["ink"], fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=0.8",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="semibold" if bold else "normal")


def line(xs, ys, c=COLORS["ink"], lw=1.2, ls="-"):
    ax.plot(xs, ys, color=c, lw=lw, ls=ls, solid_capstyle="butt")


def sw(x, y, label, c=COLORS["accent_2"]):
    ax.plot([x - 2, x + 0.6], [y, y + 1.6], color=c, lw=2)
    ax.plot([x - 2, x + 2], [y, y], "o", color=c, ms=3.5)
    ax.text(x, y + 2.4, label, ha="center", va="bottom", fontsize=7.5, color=c, fontweight="semibold")


# sources
box(2, 44, 13, 8, "Battery\nBPX 100 Wh 8S", fc=COLORS["band"])
box(2, 30, 13, 8, "Body cells\n0.198 m$^2$\n+ MPPT", fc=COLORS["band"])
line([15, 19], [48, 48]); line([15, 19], [34, 34]); line([19, 19], [34, 48])
ax.text(19.6, 41, "junction", fontsize=7, rotation=90, va="center")
# switches in + line downstream of the junction
line([19, 23], [48, 48]); sw(25, 48, "SW-A"); line([27, 30], [48, 48]); sw(32, 48, "SW-B")
line([34, 37], [48, 48]); sw(39, 48, "RBF", c=COLORS["grey"]); line([41, 46], [48, 48])
# return line
line([8, 8], [30, 26]); line([2, 0], [46, 46]); line([0, 0], [46, 26]); line([0, 23], [26, 26]); sw(25, 26, "SW-C"); line([27, 46], [26, 26])
ax.text(30, 23.3, "battery and array return", fontsize=7, color=COLORS["grey"])
# bus
line([46, 46], [26, 58], lw=2.4)
ax.text(46.8, 59, "28 V bus (PCDU)", fontsize=8, fontweight="semibold")
# loads
loads = [
    (54, "OBC + S-band RX\n(unswitched lines)", None, False),
    (46, "UHF beacon PA", "PA enable", True),
    (38, "S-band TX line", "ttc_tx", True),
    (30, "Burn wires: UHF\nantenna, ±Y wings", "FETs", True),
]
for y, name, swname, s in loads:
    if s:
        line([46, 51], [y, y]); sw(53, y, swname, c=COLORS["accent"]); line([55, 60], [y, y])
    else:
        line([46, 60], [y, y])
    box(60, y - 3, 17, 6, name, fs=7)
# iodine thruster (prop.yaml since 2026-12-04): no tank under pressure and no valve
line([46, 46], [26, 10], lw=2.4)
line([46, 51], [12, 12]); sw(53, 12, "prop line", c=COLORS["accent"]); line([55, 60], [12, 12])
box(60, 9, 17, 6, "Thruster power unit\n(grids, RF, neutraliser)", fs=7)
line([57, 57], [12, 20]); line([57, 62], [20, 20]); sw(64, 20, "heater cmd", c=COLORS["accent"]); line([66, 88.5], [20, 20]); line([88.5, 88.5], [20, 33])
box(80, 33, 17, 10, "Iodine reservoir\n0.378 kg, solid\nheater 20 W", fc=COLORS["band_2"], fs=7.5)
line([77, 94], [12, 12], ls=":"); line([94, 94], [12, 33], ls=":")
ax.text(60.5, 5.6, "firing also needs the two-step arm (300 s window)", fontsize=7, color=COLORS["grey"])
line([88.5, 88.5], [43, 48], c=COLORS["accent_2"], lw=2)
ax.add_patch(plt.Polygon([[86.5, 48], [90.5, 48], [88.5, 52.5]], fc=COLORS["grey_light"], ec=COLORS["ink"]))
ax.text(91.2, 49.6, "grids", fontsize=7.5)
ax.text(88, 59.5, "vapour only when hot:\n0.041 kPa at 25 °C, 1.95 kPa at 80 °C", ha="center", va="center", fontsize=7, color=COLORS["accent_2"])
# legend notes
ax.text(2, 4, "Orange: separation switches (inhibits, held open by the dispenser)\n"
        "Grey: RBF pin (ground only, removed at close-out)\n"
        "Blue: software-commanded switches (not counted as inhibits)\n"
        "Iodine thruster: no valve; release needs the propulsion line and the reservoir heater",
        fontsize=7.5, va="top", color=COLORS["ink"])
fig.savefig(VOL / "figures/out/fig_v2_10_1_inhibits.png", dpi=200, bbox_inches="tight")
print("wrote fig_v2_10_1_inhibits.png")
