#!/usr/bin/env python3
"""Figure 2.2 -- verification method decision tree (ECSS-E-ST-10-02 methods, demonstration as a form of test). No data."""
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
fig, ax = plt.subplots(figsize=(10, 5.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(-0.2, 6)
Q = [(5, 5.4, "Is the requirement about a document, process\nor a feature visible on the drawings?"),
     (5, 4.1, "Is it a physical property of the as-built item\n(mass, dimension, marking, workmanship)?"),
     (5, 2.8, "Can the environment or condition be\nreproduced on the ground with flight-like hardware?"),
     (5, 1.5, "Is the analysis model validated by a test,\nor the item similar to one already qualified?")]
A = [(8.6, 5.4, "Review of design (R)"), (8.6, 4.1, "Inspection (I)"), (8.6, 2.8, "Test (T)\n(demonstration if\nno measurement)"),
     (8.6, 1.5, "Analysis (A),\nor similarity"), (5, 0.35, "Plan the validating test, or close\nin orbit (commissioning)")]
for x, y, t in Q:
    box(ax, x, y, 4.2, 0.85, t, fc=COLORS["band"], fs=8)
for x, y, t in A:
    box(ax, x, y, 2.2 if x > 6 else 4.2, 0.85, t, ec=COLORS["accent_2"], fs=8)
for k in range(4):
    arrow(ax, (7.1, Q[k][1]), (7.5, Q[k][1])); ax.text(7.3, Q[k][1] + 0.12, "yes", fontsize=7, ha="center")
    arrow(ax, (5, Q[k][1] - 0.43), (5, (Q[k + 1][1] if k < 3 else A[4][1]) + 0.43))
    ax.text(5.15, Q[k][1] - 0.62, "no", fontsize=7)
ax.text(0.1, 2.15, "A test that cannot be run\nat system level is pushed\ndown a level (unit test)\nor across to analysis with\na correlated model.", fontsize=8,
        color=COLORS["grey"])
save(fig, "fig_v1_02_2_method_tree", OUT, strict=False)
