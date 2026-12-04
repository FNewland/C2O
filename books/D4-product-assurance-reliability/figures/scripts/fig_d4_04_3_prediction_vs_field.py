#!/usr/bin/env python3
"""Figure 4.3: EOSAT-1 predicted R(t) (Chapter 3 RBD, redundant and single string) against
the survival of launched CubeSats: GSFC Weibull fit (beta 0.54, eta 200.25 d) and the
approximate Kaplan-Meier points read from Kaminskiy (2015) Table 6-1; exponential model with
the same 110-day median for contrast."""
from d4_fig_common_ch01_04 import COLORS, SERIES, save, analysis
import matplotlib.pyplot as plt
import numpy as np

ch3 = analysis("ch03_rbd_eosat1"); ch2 = analysis("ch02_distributions")
d = np.linspace(0, 1100, 300)
pred = [ch3.system_r(t=x * 24)[0] for x in d]
ss = [ch3.system_r(t=x * 24, redundant=False)[0] for x in d]
weib = [ch2.weib_R(x) if x > 0 else 1.0 for x in d]
expm = np.exp(-np.log(2) / 110.0 * d)
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(d, pred, color=SERIES[0], lw=1.8, label="EOSAT-1 prediction, redundant (Ch. 3)")
ax.plot(d, ss, color=SERIES[0], lw=1.2, ls="--", label="EOSAT-1 prediction, single string")
ax.plot(d, weib, color=SERIES[1], lw=1.8, label=r"launched CubeSats, Weibull $\beta$ = 0.54, $\eta$ = 200.25 d")
ax.plot(list(ch2.KM.keys()), list(ch2.KM.values()), "s", color=SERIES[1], ms=6, label="Kaplan-Meier (approx., GSFC 2015)")
ax.plot(d, expm, color=COLORS["grey"], lw=1.0, ls=":", label="exponential with the same 110 d median")
ax.set_xlim(0, 1100); ax.set_ylim(0, 1.02)
ax.set_xlabel("days after launch"); ax.set_ylabel("probability of survival")
ax.legend(fontsize=7.8, frameon=False, loc="center right"); ax.grid(alpha=0.3)
save(fig, "fig_d4_04_3_prediction_vs_field")
