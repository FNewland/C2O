"""Fig 9.4: body momentum, wheel speeds and rod duty during a simulated dump."""
import numpy as np
from _s4style import plt, data, save, C
s = data("ch09_sim_dump.json")
fig, axs = plt.subplots(3, 1, figsize=(7.0, 6.4), sharex=True)
for key, col, lab in (("A", C["accent_3"], "k = 0.002 s$^{-1}$, configured exit"),
                      ("B", C["accent"], "k = 0.002 s$^{-1}$, run on"),
                      ("C", C["accent_2"], "k = 0.0044 s$^{-1}$ (4n), run on"),
                      ("E", C["grey"], "bang-bang, run on")):
    tr = s[key]["trace"]
    t = np.array([r[0] for r in tr]) / 60
    axs[0].plot(t, np.array([r[1] for r in tr]) * 1e3, color=col, label=lab, lw=1.5)
tr = s["B"]["trace"]; t = np.array([r[0] for r in tr]) / 60
sp = np.array([r[2] for r in tr])
for i in range(4):
    axs[1].plot(t, sp[:, i], lw=1.3, label=f"RW{i+1}")
axs[2].plot(t, [r[3] for r in tr], color=C["accent"], lw=1.2, label="k = 0.002")
trb = s["E"]["trace"]; axs[2].plot(np.array([r[0] for r in trb]) / 60, [r[3] for r in trb], color=C["grey"], lw=1, label="bang-bang")
axs[0].axhline(5, color=C["ink"], lw=0.6); axs[0].axhline(1, color=C["ink"], lw=0.6, ls=":")
axs[0].set_ylabel("|h body| (mN m s)"); axs[0].legend(fontsize=7.5)
axs[1].set_ylabel("Wheel speed (rpm)"); axs[1].legend(fontsize=7.5, ncol=4)
axs[2].set_ylabel("Largest rod duty"); axs[2].set_xlabel("Time since DESAT entry (min)"); axs[2].legend(fontsize=7.5)
save(fig, "fig_S4_09_4_dump")
