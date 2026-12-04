#!/usr/bin/env python3
"""Figure 2.1 -- the verification chain, with EOSAT-1 requirement R20 as the worked thread. No data."""
import sys
import logging
import warnings
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
VOL = REPO / "books" / "V1-assembly-integration-test"
OUT = VOL / "figures" / "out"
sys.path.append(str(REPO / "tools" / "c2o_core" / "src"))
sys.path.append(str(VOL / "analysis"))
warnings.filterwarnings("ignore")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
from c2o_core.plotting import apply_style, save, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
apply_style()


def box(ax, x, y, w, h, txt, ec=None, fc="white", fs=8, lw=1.2, **kw):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02",
                                facecolor=fc, edgecolor=ec or COLORS["accent"], lw=lw))
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, **kw)


def arrow(ax, a, b, color=None, **kw):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=color or COLORS["ink"], lw=1, **kw))
steps = [("Requirement", "R20: survive\nprotoflight\nrandom vibration"),
         ("Method", "Test (T),\nsystem level,\nprotoflight"),
         ("Model", "PFM in a\nflight-identical\ntest pod"),
         ("Test level", "8.19 grms,\n20-2000 Hz,\n1 min/axis"),
         ("Procedure", "Vibration test\nprocedure, CPT\nbefore and after"),
         ("Result", "Signature shift,\nfunctional\ncomparison"),
         ("NCR", "NCR if any\ncriterion fails;\nretest rule"),
         ("Review", "Post-test review,\nQR/AR close\nthe VCD line")]
fig, ax = plt.subplots(figsize=(12.5, 3.4)); ax.axis("off"); ax.set_xlim(0, 16); ax.set_ylim(0, 3.25)
for k, (h, t) in enumerate(steps):
    x = 1 + 2 * k
    box(ax, x, 2.3, 1.7, 0.55, h, ec=COLORS["accent"], fc=COLORS["band"], fs=9, weight="semibold")
    box(ax, x, 1.0, 1.7, 1.25, t, ec=COLORS["grey_light"], fs=7.5)
    if k < len(steps) - 1:
        arrow(ax, (x + 0.87, 2.3), (x + 1.13, 2.3))
ax.annotate("", xy=(1, 2.75), xytext=(15, 2.75),
            arrowprops=dict(arrowstyle="->", color=COLORS["accent_2"], lw=1, connectionstyle="arc3,rad=0.06"))
ax.text(8, 3.12, "evidence flows back to the requirement in the VCD", ha="center", fontsize=8, color=COLORS["accent_2"])
save(fig, "fig_v1_02_1_chain", OUT, strict=False)
