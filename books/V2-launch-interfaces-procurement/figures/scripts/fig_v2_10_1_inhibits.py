#!/usr/bin/env python3
"""Fig 10.1 -- EOSAT-1 inhibit schematic (X2 with the array-path correction of
V2-DR-12, X4 propellant path). Drawn from the architecture in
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
# propellant path
line([46, 46], [26, 10], lw=2.4)
line([46, 51], [12, 12]); sw(53, 12, "prop line", c=COLORS["accent"]); line([55, 58], [12, 12])
box(58, 9, 9, 6, "valve\ndrivers", fs=7.5)
box(80, 46, 17, 10, "Tank 560 cm$^3$\nN$_2$ 22.0 bar\nLMP-103S 0.400 kg", fc=COLORS["band_2"], fs=7.5)
line([88.5, 88.5], [46, 40], c=COLORS["accent_2"], lw=2)
line([84, 93], [40, 40], c=COLORS["accent_2"], lw=2)
for x, lab in ((84, "LV-A"), (93, "LV-B")):
    line([x, x], [40, 34], c=COLORS["accent_2"], lw=2)
    box(x - 3, 29, 6, 5, lab, fs=7)
    line([x, x], [29, 25], c=COLORS["accent_2"], lw=2)
line([84, 93], [25, 25], c=COLORS["accent_2"], lw=2)
line([88.5, 88.5], [25, 21], c=COLORS["accent_2"], lw=2)
box(85.5, 16, 6, 5, "FCV", fs=7)
line([88.5, 88.5], [16, 11], c=COLORS["accent_2"], lw=2)
ax.add_patch(plt.Polygon([[86.5, 11], [90.5, 11], [88.5, 6.5]], fc=COLORS["grey_light"], ec=COLORS["ink"]))
ax.text(92, 8.2, "thruster", fontsize=7.5)
line([67, 79], [12, 12], ls=":"); line([79, 79], [12, 31.5], ls=":"); line([79, 81], [31.5, 31.5], ls=":")
line([79, 85.5], [18.5, 18.5], ls=":")
ax.text(68, 13, "latch cmd, FCV cmd", fontsize=7, color=COLORS["grey"])
ax.text(92.5, 19.5, "latch stage\nA ∥ B counts\nas one", ha="left", va="center", fontsize=7, color=COLORS["accent_2"])
# legend notes
ax.text(2, 4, "Orange: separation switches (inhibits, held open by the dispenser)\n"
        "Grey: RBF pin (ground only, removed at close-out)\n"
        "Blue: software-commanded switches (not counted as inhibits)\n"
        "Valve seats in series on the flow path: latch, FCV",
        fontsize=7.5, va="top", color=COLORS["ink"])
fig.savefig(VOL / "figures/out/fig_v2_10_1_inhibits.png", dpi=200, bbox_inches="tight")
print("wrote fig_v2_10_1_inhibits.png")
