#!/usr/bin/env python3
"""Figure 3.2 -- random vibration PSDs. Data: analysis/ch03_test_levels.py (GEVS Tables 2.4-3/2.4-4, SPX-RPUG v11 Table 4-6)."""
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
import numpy as np
from ch03_test_levels import GEVS_WM, GEVS_Q, SPX_MPE, asd_at, envelope, grms, grms_fn
f = np.geomspace(20, 2000, 2000)
fig, ax = plt.subplots(figsize=(8.5, 6.0))
ax.loglog(f, asd_at(SPX_MPE, f), color=COLORS["grey"], lw=1.5, label=f"SpaceX rideshare MPE, P95/50 ({grms(SPX_MPE):.2f} grms)")
ax.loglog(f, 2 * asd_at(SPX_MPE, f), color=COLORS["accent_3"], lw=1.5, ls="--", label=f"MPE + 3 dB ({grms(SPX_MPE)*2**0.5:.2f} grms)")
ax.loglog(f, asd_at(GEVS_WM, f), color=COLORS["accent_4"], lw=1.5, ls=":", label=f"GEVS workmanship ({grms(GEVS_WM):.2f} grms)")
ax.loglog(f, asd_at(GEVS_Q, f), color=COLORS["grey_light"], lw=1.5, label=f"GEVS generalised qualification ({grms(GEVS_Q):.2f} grms)")
ax.loglog(f, envelope(f), color=COLORS["accent_2"], lw=2.6, label=f"EOSAT-1 protoflight envelope ({grms_fn(envelope):.2f} grms)")
ax.axvspan(59.9, 667, color=COLORS["band"], lw=0)
ax.text(200, 0.0045, "workmanship governs\n59.9-667 Hz", ha="center", fontsize=8, color=COLORS["accent"])
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Acceleration spectral density (g$^2$/Hz)")
ax.set_xlim(20, 2000); ax.set_ylim(3e-3, 0.3); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=8)
save(fig, "fig_v1_03_2_random_psd", OUT, strict=False)
