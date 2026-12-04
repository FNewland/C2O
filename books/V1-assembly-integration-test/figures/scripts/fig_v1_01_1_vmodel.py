#!/usr/bin/env python3
"""Figure 1.1 -- V-model with the AIT half highlighted and V1 chapter numbers. No data."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.append(str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS  # noqa: E402
import warnings  # noqa: E402
warnings.filterwarnings('ignore')
import logging  # noqa: E402
logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon  # noqa: E402

apply_style()
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.set_xlim(0, 10); ax.set_ylim(-0.3, 6); ax.axis("off")
ax.add_patch(Polygon([[5.0, -0.3], [9.9, -0.3], [9.9, 5.9], [6.6, 5.9]], closed=True,
                     facecolor=COLORS["band_2"], edgecolor="none", zorder=0))
ax.text(9.8, -0.2, "Phase D: assembly, integration and test (this book)", ha="right", fontsize=9,
        color=COLORS["accent_2"], weight="semibold")
left = [("Mission and system\nrequirements", 1.0, 5.0, "SRR"), ("System design", 1.8, 3.9, "PDR"),
        ("Subsystem and unit\ndesign", 2.6, 2.8, "CDR"), ("Unit build, buy\nand acceptance", 3.4, 1.7, "")]
right = [("Unit integration,\nsafe-to-mate\nCh. 4, 8", 6.6, 1.7, "MIP"),
         ("System integration,\nfunctional tests\nCh. 7, 8", 7.4, 2.8, "TRR"),
         ("Environmental tests\nCh. 9-12", 8.2, 3.9, "QR / AR"),
         ("System validation,\nshipping, hand-over\nCh. 13-15", 9.0, 5.0, "ORR, FRR, LRR")]
bottom = ("Manufacture\nand procure", 5.0, 0.45)
for txt, x, y, rv in left + right:
    ax.add_patch(FancyBboxPatch((x - 0.75, y - 0.38), 1.5, 0.76, boxstyle="round,pad=0.02",
                                facecolor="white", edgecolor=COLORS["accent"], lw=1.3))
    ax.text(x, y, txt, ha="center", va="center", fontsize=8)
    if rv:
        ax.text(x, y + 0.5, rv, ha="center", fontsize=8, color=COLORS["accent_2"], weight="semibold")
ax.add_patch(FancyBboxPatch((bottom[1] - 0.75, bottom[2] - 0.38), 1.5, 0.76, boxstyle="round,pad=0.02",
                            facecolor="white", edgecolor=COLORS["grey"], lw=1.3))
ax.text(bottom[1], bottom[2], bottom[0], ha="center", va="center", fontsize=8)
pts_l = [(x, y) for _, x, y, _ in left] + [(bottom[1], bottom[2])]
pts_r = [(bottom[1], bottom[2])] + [(x, y) for _, x, y, _ in right]
for a, b in zip(pts_l[:-1], pts_l[1:]):
    ax.annotate("", xy=(b[0] - 0.2, b[1] + 0.38), xytext=(a[0] + 0.1, a[1] - 0.38),
                arrowprops=dict(arrowstyle="->", color=COLORS["ink"], lw=1))
for a, b in zip(pts_r[:-1], pts_r[1:]):
    ax.annotate("", xy=(b[0] - 0.1, b[1] - 0.38), xytext=(a[0] + 0.2, a[1] + 0.38),
                arrowprops=dict(arrowstyle="->", color=COLORS["ink"], lw=1))
for (_, xl, yl, _), (_, xr, yr, _) in zip(left, right[::-1]):
    ax.annotate("", xy=(xr - 0.78, yr), xytext=(xl + 0.78, yl),
                arrowprops=dict(arrowstyle="<->", color=COLORS["grey_light"], lw=1, ls="--"))
ax.text(5.0, 5.35, "verified against", ha="center", fontsize=8, color=COLORS["grey"])
ax.text(0.1, 5.85, "Chapters 1-3 plan the right-hand side from the left-hand side", fontsize=9,
        color=COLORS["accent"])
save(fig, "fig_v1_01_1_vmodel", REPO / "books/V1-assembly-integration-test/figures/out", strict=False)
