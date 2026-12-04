"""Figure 4.3: watchdog bite and recovery timeline for EOSAT-1 with the configured 30 s
timeout and the 10 s auto-boot/CRC window (analysis/ch04_boot_timeline.json); the 10 s
manual timeout is shown for comparison."""
import json
import numpy as np
from _s6style_ch01_04 import *
import matplotlib.pyplot as plt

style()
d = json.loads((ANALYSIS / "ch04_boot_timeline.json").read_text())
twd, taut, tb = d["T_WD_CFG"], d["T_AUTO"], d["T_BEACON"]
t = np.linspace(-10, 60, 1401)
fig, axs = plt.subplots(3, 1, figsize=(7.0, 4.6), sharex=True, gridspec_kw=dict(height_ratios=[1.3, 1, 1]))
# watchdog counter
ax = axs[0]
ctr = np.where(t < 0, (t % 1.0), np.where(t < twd, t, 0))
ax.plot(t, ctr, color=BLUE, lw=1.2, label="config 30 s")
ctr_m = np.where(t < 0, (t % 1.0), np.where(t < d["T_WD_MAN"], t, 0))
ax.plot(t, ctr_m, color=ORANGE, lw=1.0, ls="--", label="manual 10 s")
ax.axhline(twd, color=BLUE, lw=0.7, ls=":"); ax.axhline(d["T_WD_MAN"], color=ORANGE, lw=0.7, ls=":")
ax.set_ylabel("watchdog\ncount (s)", fontsize=8); ax.set_ylim(-1, 34)
ax.legend(loc="center right", fontsize=7, ncol=1)
ax.annotate("last kick: application hangs", (0, 0), xytext=(3, 20), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.8))
ax.annotate("bite", (twd, twd), xytext=(twd + 3, 26), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.8))
# software image
ax = axs[1]
img = np.where(t < twd, 1, np.where(t < twd + taut, 0, 1))
ax.step(t, img, where="post", color=GREEN, lw=1.4)
ax.fill_between(t, 0, 1, where=(t >= 0) & (t < twd), color=LIGHT2, step="post", label="hung (no TM)")
ax.fill_between(t, 0, 1, where=(t >= twd) & (t < twd + taut), color=LIGHT, step="post")
ax.text(twd + taut / 2, 0.35, "boot-\nloader", ha="center", fontsize=6.5)
ax.text(twd / 2, 0.45, "application hung: no HK, actuators hold last command", ha="center", fontsize=6.8)
ax.set_yticks([0, 1]); ax.set_yticklabels(["0", "1"]); ax.set_ylabel("sw_image", fontsize=8); ax.set_ylim(-0.2, 1.3)
# beacon
ax = axs[2]
phase = 5.0
for tbk in np.arange(-10 + phase, 60, tb):
    ax.plot([tbk, tbk], [0, 1], color=PURPLE, lw=1.6)
ax.text(-9.5, 0.55, "SID 11 every 30 s (phase arbitrary)", fontsize=6.8, color=PURPLE)
ax.set_yticks([]); ax.set_ylabel("beacon", fontsize=8); ax.set_ylim(0, 1.3)
ax.set_xlabel("time after last watchdog kick (s)")
ax.axvline(twd + taut, color=GREY, lw=0.8, ls=":")
for a in axs:
    a.axvline(twd + taut, color=GREY, lw=0.6, ls=":")
axs[1].text(twd + taut + 0.8, 1.08, f"application back at {twd + taut:.0f} s", fontsize=6.8, color=GREY)
axs[0].set_xlim(-10, 60)
fig.tight_layout()
save(fig, "fig_S6_04_3_wd_timeline")
