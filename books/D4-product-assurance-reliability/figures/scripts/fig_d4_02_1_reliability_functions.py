#!/usr/bin/env python3
"""Figure 2.1: f(t), F(t), R(t) and h(t) for Weibull shapes 0.5, 1 (exponential) and 3, all
with characteristic life eta = 1 (time in units of eta). Analytic."""
from d4_fig_common_ch01_04 import COLORS, SERIES, save
import matplotlib.pyplot as plt
import numpy as np

t = np.linspace(1e-3, 2.5, 600)
fig, axs = plt.subplots(2, 2, figsize=(9, 6.2), sharex=True)
for b, c in zip((0.5, 1.0, 3.0), SERIES):
    R = np.exp(-t**b); h = b * t**(b - 1); f = h * R
    lab = rf"$\beta$ = {b:g}" + (" (exponential)" if b == 1 else "")
    axs[0, 0].plot(t, f, color=c, lw=1.6, label=lab)
    axs[0, 1].plot(t, 1 - R, color=c, lw=1.6)
    axs[1, 0].plot(t, R, color=c, lw=1.6)
    axs[1, 1].plot(t, h, color=c, lw=1.6)
for ax, ttl, yl in zip(axs.flat, ("failure density f(t)", "unreliability F(t)", "reliability R(t)", "hazard rate h(t)"),
                       ((0, 2.0), (0, 1.02), (0, 1.02), (0, 6))):
    ax.set_title(ttl, fontsize=10); ax.set_ylim(*yl); ax.grid(alpha=0.3)
for ax in axs[1]:
    ax.set_xlabel(r"time $t/\eta$")
axs[1, 0].axhline(np.exp(-1), color=COLORS["grey"], ls=":", lw=1)
axs[1, 0].text(1.55, np.exp(-1) + 0.04, r"$R(\eta) = e^{-1}$ for every $\beta$", fontsize=8, color=COLORS["grey"])
axs[0, 0].legend(fontsize=8, frameon=False)
fig.tight_layout()
save(fig, "fig_d4_02_1_reliability_functions")
