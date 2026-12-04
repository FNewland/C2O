#!/usr/bin/env python3
"""Figure 13.1: EOSAT-1 verification flow by level and stage (D2 Ch 13).
Levels: unit/equipment, subsystem, spacecraft, ground and operations, in orbit.
Stages: qualification (EM/FlatSat, protoflight), acceptance, pre-launch (ORR),
in-orbit (commissioning). Data: D2 Chapter 13 verification plan (X-07 model philosophy)."""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8})
OUT = pathlib.Path(__file__).resolve().parents[1] / "out" / "fig_d2_13_1_vflow.png"

stages = ["Qualification\n(EM, FlatSat,\nPFM protoflight)", "Acceptance\n(PFM, to AR)",
          "Pre-launch\n(validation,\nto ORR)", "In orbit\n(LEOP and\ncommissioning)"]
levels = ["Unit /\nequipment", "Subsystem", "Spacecraft", "Ground segment\nand operations"]
cells = {
    (0, 0): "Imager EM tests\nCatalogue unit data\nreview (heritage)",
    (1, 0): "FlatSat: EPS bus,\nOBC-payload, AOCS\nin the loop",
    (2, 0): "PFM: random vibration,\nthermal vacuum,\nmass properties",
    (0, 1): "Unit acceptance\ndata packages\n(suppliers)",
    (1, 1): "Subsystem functional\ntests after\nintegration",
    (2, 1): "Functional and RF tests,\nmass 12.40 kg (RFD),\nFCA / PCA",
    (3, 1): "MCS and stations\nagainst the\nspacecraft database",
    (2, 2): "End-to-end data flow\nthrough a station",
    (3, 2): "73 cards flown on the\nsimulator; audit;\nLEOP simulations",
    (1, 3): "Unit checkout\n(COM-001 ... COM-010)",
    (2, 3): "Pointing, first light,\ncalibration\n(COM-011 ... COM-013)",
    (3, 3): "Operations team and\nground segment in use",
}
colors = ["#0072B2", "#009E73", "#E69F00", "#CC79A7"]
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=200)
W, H = 1.0, 0.8
for j, s in enumerate(stages):
    ax.text(j * 1.1 + W / 2, 4 * 0.9 + 0.15, s, ha="center", va="bottom", fontsize=7.5, weight="bold")
for i, l in enumerate(levels):
    y = (3 - i) * 0.9
    ax.text(-0.08, y + H / 2, l, ha="right", va="center", fontsize=7.5, weight="bold")
    for j in range(4):
        x = j * 1.1
        txt = cells.get((i, j))
        fc = colors[j] if txt else "#FFFFFF"
        box = FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.0,rounding_size=0.05",
                             fc=fc, alpha=0.18 if txt else 1, ec="#666666" if txt else "#DDDDDD", lw=0.6)
        ax.add_patch(box)
        if txt:
            ax.text(x + W / 2, y + H / 2, txt, ha="center", va="center", fontsize=6.3)
ax.annotate("", xy=(4.3, -0.18), xytext=(0.0, -0.18),
            arrowprops=dict(arrowstyle="->", color="#444444", lw=0.8))
ax.text(2.2, -0.36, "evidence flows to the VCD; each line closes at its planned stage", ha="center", fontsize=6.8, style="italic")
ax.set_xlim(-1.1, 4.45); ax.set_ylim(-0.45, 4.35); ax.axis("off")
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
