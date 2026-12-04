#!/usr/bin/env python3
"""Figure 1.2 -- review chain from CDR to launch on the EOSAT-1 AIT timeline (days from ch04_ait_schedule.py); review content from ECSS-M-ST-10 and O1 Table 12.3."""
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
T, es, ef, *_ = cpm(ACTS)
rev = [  # name, day, documents
    ("CDR", -20, "Product baseline,\nVCD with methods,\nAIT plan"),
    ("MIP / TRR\nvibration", es["A12"], "Test spec and\nprocedure, CPT\nresults, as-built"),
    ("TRR\nTVAC", es["A15"], "Post-vibration\nresults, NCR status,\nchamber readiness"),
    ("QR + AR\n(protoflight)", ef["A20"], "Test reports, VCD\nclosed, open NCRs,\nwaivers"),
    ("Pre-ship\nreview", ef["A21"], "EIDP, shipping\nplan, battery SoC"),
    ("ORR", T + 25, "Validated database\nand procedures,\nteam readiness"),
    ("FRR / LRR", T + 48, "Integrated status,\nlaunch site checks"),
]
fig, ax = plt.subplots(figsize=(10, 3.8))
ax.axhline(0, color=COLORS["ink"], lw=1.2)
ax.axvspan(0, T, color=COLORS["band_2"], lw=0)
ax.text(T / 2, 1.15, f"EOSAT-1 AIT campaign, {T} working days (Chapter 4)", ha="center", fontsize=9,
        color=COLORS["accent_2"])
for k, (n, d, doc) in enumerate(rev):
    up = 1 if k % 2 == 0 else -1
    ax.plot(d, 0, "D", color=COLORS["accent"], ms=8)
    ax.text(d, 0.18 * up + (0.0 if up > 0 else -0.05), n, ha="center", va="bottom" if up > 0 else "top",
            fontsize=8, weight="semibold", color=COLORS["accent"])
    ax.text(d, 0.62 * up, doc, ha="center", va="bottom" if up > 0 else "top", fontsize=7, color=COLORS["ink"])
ax.set_ylim(-1.1, 1.25); ax.set_xlim(-35, T + 62); ax.set_yticks([])
ax.set_xlabel("Working days from the start of AIT"); ax.grid(False)
ax.spines["left"].set_visible(False)
save(fig, "fig_v1_01_2_reviews", OUT, strict=False)
