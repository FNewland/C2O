#!/usr/bin/env python3
"""Figure 4.2 -- EOSAT-1 AIT flow with functional-test brackets (redrawn; EOSAT-1-specific)."""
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
steps = [("Integration\nS0-S4", "int"), ("Initial CPT", "ft"), ("Deployment\ntest", "env"), ("Mass properties,\ndipole", "env"),
         ("Random vib.\n+ signatures", "env"), ("Reduced\nfunctional", "ft"), ("Bake-out, TB,\n4 TVAC cycles", "env"),
         ("Post-TVAC CPT", "ft"), ("RF self-compat.,\nRF compat.", "env"), ("System valid.\ntest (ops)", "ft"),
         ("Final deploy.\ntest", "env"), ("Final CPT,\ninhibits", "ft"), ("Pre-ship review,\nshipping", "int")]
fig, ax = plt.subplots(figsize=(14, 3.6)); ax.axis("off"); ax.set_xlim(-0.3, 13.1); ax.set_ylim(-0.5, 2.6)
col = {"int": COLORS["grey"], "ft": COLORS["accent"], "env": COLORS["accent_2"]}
for k, (t, kind) in enumerate(steps):
    x = 0.5 + k
    y = 1.6 if k % 2 == 0 else 0.6
    box(ax, x, y, 0.95, 0.75, t, ec=col[kind], fc=COLORS["band"] if kind == "ft" else "white", fs=7)
    if k:
        px = x - 1; py = 1.6 if (k - 1) % 2 == 0 else 0.6
        arrow(ax, (px + 0.3, py + (-0.38 if py > y else 0.38)), (x - 0.3, y + (0.38 if py > y else -0.38)))
ax.text(0, 2.45, "Filled boxes: functional or performance tests that bracket each environmental test (orange).",
        fontsize=8, color=COLORS["accent"])
save(fig, "fig_v1_04_2_ait_flow", OUT, strict=False)
