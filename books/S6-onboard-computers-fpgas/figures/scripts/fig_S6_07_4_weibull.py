#!/usr/bin/env python3
"""Fig 7.4 -- assumed Weibull heavy-ion cross sections of the GR712RC on-chip SRAM (sigma_sat from
Sturesson 2011; onset L0 = 0.5/1/3 MeV cm2/mg assumed, W = 15, s = 1.5) against the integral LET
spectrum at the OBC (D3, BON2020 LIS and force field 400 MV)."""
import json
import numpy as np
from s6_ch05_08_style import apply, save, C
from ch05_08_common import D3
import matplotlib.pyplot as plt

apply()
see = json.loads((D3 / "ch07_see_rate.out.json").read_text())["gcr_LIS_integral_LET_spectrum"]
Lc = np.array(see["L"])
fig, ax = plt.subplots(figsize=(6.4, 3.6))
Lx = np.logspace(-1, 2.1, 400)
for L0, col in ((0.5, C["sky"]), (1.0, C["blue"]), (3.0, C["purple"])):
    sig = np.where(Lx > L0, 1.6e-8 * (1 - np.exp(-((Lx - L0).clip(0) / 15) ** 1.5)), np.nan)
    ax.loglog(Lx, sig, color=col, lw=1.6, label=f"Weibull, $L_0$ = {L0:g}")
ax.axhline(1.6e-8, color=C["grey"], lw=0.8, ls=":")
ax.text(0.12, 1.9e-8, "measured saturation 1.6×10$^{-8}$ cm$^2$/bit", fontsize=8, color=C["grey"])
ax.axvspan(1.1, 67.7, color=C["band"], lw=0)
ax.text(1.2, 2.2e-12, "LET range of the test (1.1–67.7)", fontsize=8, color=C["grey"])
ax.set_xlabel("LET (MeV cm$^2$/mg)"); ax.set_ylabel("Cross section (cm$^2$/bit)")
ax.set_ylim(1e-12, 1e-7); ax.set_xlim(0.1, 120)
ax2 = ax.twinx()
ax2.loglog(Lc, see["F_gt_L"], color=C["orange"], lw=1.3, label="integral flux, LIS")
ax2.loglog(Lc, see["F_gt_L_FF400"], color=C["orange"], lw=1.0, ls="--", label="integral flux, 400 MV")
ax2.set_ylabel("Flux with LET > L at the OBC (cm$^{-2}$ s$^{-1}$)", color=C["orange"])
ax2.set_ylim(1e-9, 1e1); ax2.spines["right"].set_visible(True)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, fontsize=7.5)
save(fig, "fig_S6_07_4_weibull")
