#!/usr/bin/env python3
"""Figure 4.3 -- EOSAT-1 AIT Gantt chart with critical path. Data: analysis/ch04_ait_schedule.py."""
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
from ch04_ait_schedule import ACTS, cpm
T, es, ef, ls, lf, tf, _ = cpm(ACTS)
fig, ax = plt.subplots(figsize=(10, 6.4))
for k, a in enumerate(ACTS):
    i = a[0]; y = len(ACTS) - k
    c = COLORS["accent_2"] if tf[i] == 0 else COLORS["accent"]
    ax.barh(y, a[2], left=es[i], color=c, height=0.6)
    if tf[i]:
        ax.barh(y, tf[i], left=ef[i], color="none", edgecolor=COLORS["grey"], hatch="///", height=0.6, lw=0.5)
    ax.text(-1, y, f"{i} {a[1][:62]}", ha="right", va="center", fontsize=7)
ax.set_yticks([]); ax.set_xlim(-0.5, T + 2); ax.set_xlabel("Working days from start of AIT")
ax.spines["left"].set_visible(False)
ax.barh(-1, 0, color=COLORS["accent_2"], label="critical (zero total float)")
ax.barh(-1, 0, color=COLORS["accent"], label="non-critical")
ax.barh(-1, 0, color="none", edgecolor=COLORS["grey"], hatch="///", label="total float")
ax.set_ylim(0.3, len(ACTS) + 0.7); ax.legend(loc="lower left", fontsize=8)
save(fig, "fig_v1_04_3_gantt", OUT, strict=False)
