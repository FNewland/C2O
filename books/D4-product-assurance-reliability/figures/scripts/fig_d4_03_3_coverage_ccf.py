#!/usr/bin/env python3
"""Figure 3.3: benefit of the cold-redundant OBC pair (ratio of single-unit unreliability to
pair unreliability at 3 years) against switching coverage c and common-cause fraction beta.
Model: R = exp(-beta*l*T) * exp(-(1-beta)*l*T) * [1 + c (1 - exp(-d (1-beta) l T)) / d]."""
from d4_fig_common_ch01_04 import COLORS, save, analysis
import matplotlib.pyplot as plt
import numpy as np

ch3 = analysis("ch03_rbd_eosat1")
f = ch3.FIT["obc"]; T = ch3.T
cs = np.linspace(0.80, 1.0, 81); bs = np.linspace(0.0, 0.10, 81)
C, B = np.meshgrid(cs, bs)
Rp = np.vectorize(lambda c, b: ch3.r_exp(b * f) * ch3.r_cold((1 - b) * f, c=c))(C, B)
benefit = (1 - ch3.r_exp(f)) / (1 - Rp)
fig, ax = plt.subplots(figsize=(7.4, 4.8))
lv = [3, 4, 5, 7, 10, 15, 20, 30, 40]
cf = ax.contourf(C, B, benefit, levels=[2] + lv + [50], cmap="Blues")
cl = ax.contour(C, B, benefit, levels=lv, colors=COLORS["ink"], linewidths=0.6)
ax.clabel(cl, fmt=lambda v: f"x{v:g}", fontsize=7.5)
ax.plot([1.0], [0.0], "o", color=COLORS["accent_2"])
ax.annotate(r"baseline c = 1, $\beta$ = 0: x" + f"{benefit[0, -1]:.1f}", (1.0, 0.0), (0.81, 0.006), fontsize=8, color=COLORS["accent_2"],
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"),
            arrowprops=dict(arrowstyle="-", color=COLORS["accent_2"], lw=0.7))
ax.set_xlabel("switching coverage c"); ax.set_ylabel(r"common-cause fraction $\beta$")
fig.colorbar(cf, ax=ax, label="single-unit unreliability / pair unreliability")
save(fig, "fig_d4_03_3_coverage_ccf")
