#!/usr/bin/env python3
"""Figure 4.1 -- EOSAT-1 integration tree. Data: analysis/ch04_ait_schedule.py INTEGRATION_TREE."""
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
from ch04_ait_schedule import INTEGRATION_TREE
fig, ax = plt.subplots(figsize=(10, 6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(-1.3, 6.4)
stages = list(INTEGRATION_TREE.items())
y0 = 5.6
prev = None
for k, (st, units) in enumerate(stages):
    y = y0 - 1.3 * k
    box(ax, 6.6, y, 2.6, 0.7, st.split(" ", 1)[1] + "\n(" + st.split(" ")[0] + ")", fc=COLORS["band"], fs=8.5, weight="semibold")
    for m, u in enumerate(units):
        uy = y + 0.45 - 0.9 * m / max(len(units) - 1, 1) if len(units) > 1 else y
        ax.text(3.9, uy, u, ha="right", va="center", fontsize=7.5)
        ax.plot([3.95, 5.25], [uy, y], color=COLORS["grey_light"], lw=0.8)
    if prev is not None:
        arrow(ax, (6.6, prev - 0.36), (6.6, y + 0.36))
    prev = y
    checks = ["Bench harness continuity and isolation", "Safe-to-mate, first power-on", "Interface and functional checks per unit",
              "Payload and propulsion interface checks", "Initial CPT, deployment test, mass properties"][k]
    ax.text(8.05, y, checks, fontsize=7.5, va="center", color=COLORS["accent_2"])
box(ax, 6.6, -0.85, 2.6, 0.55, "EOSAT-1 PFM ready for\nenvironmental tests", ec=COLORS["accent_2"], fs=8)
arrow(ax, (6.6, prev - 0.36), (6.6, -0.57))
save(fig, "fig_v1_04_1_integration_tree", OUT, strict=False)
