#!/usr/bin/env python3
"""Figure 1.2: from mission need to RF requirement to verification method and level
(schematic of the flow used in Worked Example 1.1; ECSS-E-ST-10-02 methods T/A/I/R)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

apply_style()
fig, ax = plt.subplots(figsize=(9.0, 4.2))
ax.set_xlim(0, 100); ax.set_ylim(0, 46); ax.axis("off")


def box(x, y, w, h, t, fc, ec, fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)


def arr(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.9, color=COLORS["ink"]))


cols = [(2, "Mission need"), (22, "Function"), (42, "RF requirement\n(shall, number, condition)"),
        (64, "Verification method"), (84, "Level and evidence")]
for x, t in cols:
    ax.text(x + 7, 43.5, t, ha="center", fontsize=8, weight="semibold")
rows = [
    ("Dump one image\nper pass", "Telemetry\ntransmission", "HIGH rung 128 kbit/s,\nBER ≤ 1e-5 at 10° elevation", "Analysis (budget)\n+ Test (BER)", "Unit test; system\nRF compatibility test"),
    ("Command the\nspacecraft in\nany attitude", "Telecommand\nreception", "Sensitivity ≤ −120 dBm\nat 4 kbit/s, BER ≤ 1e-5", "Test (conducted)", "Unit test;\nTVAC functional"),
    ("Stay within\nthe licence", "Spectrum\nuse", "Occupied bandwidth\n≤ licensed value; spurious\n≤ −60 dBc", "Test (spectrum\nanalyser)", "Unit and system\nconducted test"),
    ("Survive loss of\nthe prime chain", "Independent\nbeacon", "Beacon on separate PA,\nantenna and power path", "Inspection +\nReview of design", "Drawing, harness\nand FMEA review"),
]
for i, r in enumerate(rows):
    y = 32 - i * 10
    fcs = [COLORS["band"], COLORS["band"], COLORS["band_2"], COLORS["band"], COLORS["band"]]
    ecs = [COLORS["accent"], COLORS["accent"], COLORS["accent_2"], COLORS["accent"], COLORS["accent"]]
    for j, (x, _) in enumerate(cols):
        box(x, y, 14 if j != 2 else 18, 7.5, r[j], fcs[j], ecs[j], fs=6.6)
    for j in range(4):
        x0 = cols[j][0] + (14 if j != 2 else 18) + 0.6
        arr(x0, y + 3.75, cols[j + 1][0] - 0.6, y + 3.75)
out = VOL / "figures" / "out" / "fig_s8_01_2_rvm.png"
fig.savefig(out, dpi=200, bbox_inches="tight")
print("wrote", out)
