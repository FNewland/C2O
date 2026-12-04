#!/usr/bin/env python3
"""Figure 7.1: orbit-determination flow (schematic): measurements and a priori into the estimator,
dynamics and measurement models, residual and consistency checks, products. Drawn from first principles.
Output: figures/out/fig_s5_07_1_flow.png (200 dpi)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

VOL = Path(__file__).resolve().parents[2]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "figure.facecolor": "white"})
fig, ax = plt.subplots(figsize=(7.0, 3.9))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")


def box(x, y, w, h, text, fc="#e8eef5", ec="#1f4e79"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.2)


def arrow(x1, y1, x2, y2, text=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#1f1f1f", lw=1.0))
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, text, ha="center", fontsize=7.2, color="#6e6e6e")


box(0.1, 4.4, 2.2, 1.1, "Measurements z_k\nGPS fixes (HK SID 12)\nranges (TDM)")
box(0.1, 2.6, 2.2, 1.1, "A priori state and\ncovariance\n(TLE, last solution)")
box(0.1, 0.8, 2.2, 1.1, "Models\nforces, B, stations,\nnoise (W_k)")
box(3.3, 2.3, 2.6, 1.9, "Estimator\nbatch: normal equations\n(H^T W H) dx = H^T W dz\nsequential: EKF\npredict / update", fc="#fdf0e6", ec="#c55a11")
box(7.0, 4.4, 2.8, 1.1, "Residuals and tests\nnormalised RMS, NEES, NIS,\nbias with elevation, outliers")
box(7.0, 2.6, 2.8, 1.1, "Estimate and covariance\nstate, B or C_D, biases\n(formal and consider)")
box(7.0, 0.8, 2.8, 1.1, "Products\nprediction, OEM for screening,\npasses, burn calibration")
arrow(2.3, 4.95, 3.3, 3.8)
arrow(2.3, 3.15, 3.3, 3.25)
arrow(2.3, 1.35, 3.3, 2.7)
arrow(5.9, 3.8, 7.0, 4.95)
arrow(5.9, 3.25, 7.0, 3.15)
arrow(8.4, 2.6, 8.4, 1.9)
ax.annotate("", xy=(4.6, 4.2), xytext=(8.4, 5.5), arrowprops=dict(arrowstyle="->", color="#c55a11", lw=1.0,
            connectionstyle="arc3,rad=0.35", ls="--"))
ax.text(4.2, 5.55, "edit data, change model, iterate", fontsize=7.2, color="#c55a11", ha="center")
fig.tight_layout()
fig.savefig(VOL / "figures" / "out" / "fig_s5_07_1_flow.png", dpi=200)
