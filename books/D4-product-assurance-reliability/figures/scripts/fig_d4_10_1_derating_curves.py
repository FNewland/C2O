#!/usr/bin/env python3
"""Fig 10.1 -- Load ratio against temperature: ceramic capacitor voltage (left) and chip resistor power
(right), EEE-INST-002 Table 4 versus ECSS-Q-ST-30-11C Rev.2 Tables 6-1 and 6-30. EEE-INST-002 limits
refer to ambient temperature, ECSS to case temperature; both drawn on one axis for comparison."""
import numpy as np
import matplotlib.pyplot as plt
import style_ch09_12 as S
S.apply()
T = np.linspace(-20, 130, 601)
eee_c = np.where(T <= 110, 0.60, np.nan)
ecss_c = np.where(T <= 85, 0.60, np.where(T <= 110, 0.60 - 0.20 * (T - 85) / 25, np.nan))
eee_r = np.where(T <= 70, 0.60, np.where(T <= 118, 0.60 * (118 - T) / 48, 0.0))
ecss_r = np.where(T <= 85, 0.50, np.where(T <= 125, 0.50 * (125 - T) / 40, 0.0))
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for ax, a, b, title in ((axs[0], eee_c, ecss_c, "Ceramic capacitor: voltage"), (axs[1], eee_r, ecss_r, "Chip resistor (RM): power")):
    ax.plot(T, a * 100, color=S.BLUE, lw=1.8, label="EEE-INST-002 (ambient)")
    ax.plot(T, b * 100, color=S.ORANGE, lw=1.8, ls="--", label="ECSS-Q-ST-30-11C Rev.2 (case)")
    ax.axvspan(-20, 60, color=S.BAND, zorder=0)
    ax.set_title(title, loc="left"); ax.set_xlabel("Temperature (°C)"); ax.set_xlim(-20, 130); ax.set_ylim(0, 70)
axs[0].set_ylabel("Allowed load ratio (% of rating)")
axs[0].text(-17, 5, "OBC unit band\n−20 to +60 °C", fontsize=7.5, color=S.BLUE)
axs[0].legend(loc="lower left", fontsize=7.5, bbox_to_anchor=(0.0, 0.18))
S.save(fig, "fig_d4_10_1_derating_curves")
