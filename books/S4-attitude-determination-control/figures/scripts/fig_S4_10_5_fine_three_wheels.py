"""Fig 10.5: FINE_POINT error on four and three wheels, and a wheel lost in FINE."""
import numpy as np
from _s4style import plt, data, save, C
s = data("ch10_sim.json")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 3.6))
for key, col, lab in (("fine4", C["accent"], "four wheels"), ("fine3", C["accent_2"], "three wheels (RW4 off)")):
    ev = np.array(s[key]["ev"]); md = np.array(s[key]["mode_tr"])
    tot = np.linalg.norm(ev[:, :2], axis=1) * 3600
    t = np.arange(len(tot))
    tt = np.where(md == 5, tot, np.nan)
    a1.plot(t / 60, tt, color=col, lw=0.8, label=f"{lab}: mean {np.nanmean(tt):.0f}\"")
a1.axhline(0.05 * 3600, color=C["ink"], lw=0.7); a1.text(0.3, 186, "capture gate 0.05° = 180\"", fontsize=7.5)
a1.set_xlim(0, 16); a1.set_ylim(0, 260)
a1.set_xlabel("Time in FINE_POINT (min)"); a1.set_ylabel("Line-of-sight error (arcsec)"); a1.legend(fontsize=7.5, loc="upper right", bbox_to_anchor=(1.0, 1.02))
tr = np.array(s["wloss"]["trace"])
a2.semilogy(tr[:, 0], np.maximum(tr[:, 1], 1e-3), color=C["accent_4"])
a2.axhline(0.05, color=C["ink"], lw=0.7)
a2.set_xlabel("Time after RW4 disabled in FINE (s)"); a2.set_ylabel("Total pointing error (deg)")
a2.set_xlim(0, 300); a2.set_title("RW4 isolated in FINE: bias momentum braked into the body", fontsize=9)
fig.tight_layout()
save(fig, "fig_S4_10_5_fine_three_wheels")
