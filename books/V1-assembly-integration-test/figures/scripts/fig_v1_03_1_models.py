#!/usr/bin/env python3
"""Figure 3.1 -- model philosophy options as model-flow diagrams. No data."""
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
lanes = [
    ("PFM only", [("Units\n(acceptance)", 0), ("PFM integration", 1), ("PFM protoflight\ncampaign", 2), ("Flight", 3)]),
    ("EM (FlatSat) + PFM\n(EOSAT-1, V1-X01)", [("EM units on\nFlatSat", 0), ("Software, EGSE,\nprocedures, faults", 1),
                                               ("PFM protoflight\ncampaign", 2), ("Flight", 3)]),
    ("QM + FM", [("QM integration", 0), ("QM qualification\ncampaign", 1), ("FM acceptance\ncampaign", 2), ("Flight", 3)]),
]
fig, ax = plt.subplots(figsize=(10, 4.2)); ax.axis("off"); ax.set_xlim(-1.9, 8.2); ax.set_ylim(-1.0, 3.4)
for r, (name, steps) in enumerate(lanes):
    y = 2.7 - 1.25 * r
    ax.text(-1.85, y, name, va="center", fontsize=9, weight="semibold", color=COLORS["accent"])
    for t, k in steps:
        x = 0.9 + 2.0 * k
        fc = COLORS["band_2"] if "campaign" in t else ("white" if t != "Flight" else COLORS["band"])
        box(ax, x, y, 1.75, 0.8, t, fc=fc)
        if k:
            arrow(ax, (x - 1.12, y), (x - 0.88, y))
sim_y = -0.7
box(ax, 4.0, sim_y, 6.5, 0.45, "Software validation facility: the open simulator with the flight database (all options)",
    ec=COLORS["accent_3"], fs=8)
ax.text(8.15, 3.25, "shaded: environmental test campaign", ha="right", fontsize=8, color=COLORS["accent_2"])
save(fig, "fig_v1_03_1_models", OUT, strict=False)
