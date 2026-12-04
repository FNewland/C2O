"""Fig 11.5 -- wing currents and deployment status after the deploy commands, nominal and with the
-Y wing deployed but dead (production EPS model of the simulator; ch11_deploy_tm)."""
import numpy as np
from _style import C, analysis, plt, save

r = analysis("ch11_deploy_tm")
fig, axs = plt.subplots(2, 1, figsize=(6.8, 4.6), sharex=True)
for ax, key, title in ((axs[0], "nominal", "Nominal deployment"), (axs[1], "failed_my", "−Y wing reports deployed, produces nothing")):
    x = r[key]
    t = np.array(x["t"]) / 60
    ax.plot(t, x["wing_py_A"], color=C[0], lw=1.4, label="+Y wing current")
    ax.plot(t, x["wing_my_A"], color=C[1], lw=1.4, ls="--", label="−Y wing current")
    ecl = np.array(x["eclipse"])
    ax.fill_between(t, 0, 1.3, where=ecl, color="#eeeeee", lw=0, label="eclipse")
    ax2 = ax.twinx()
    ax2.step(t, x["status"], color=C[6], lw=1.0, where="post")
    ax2.set_ylim(-0.2, 3.5)
    ax2.set_yticks([0, 1, 3])
    ax2.set_ylabel("wing_status", fontsize=7.5, color="#555555")
    ax2.spines["right"].set_visible(True)
    ax.set_ylim(0, 1.3)
    ax.set_ylabel("Current (A)")
    ax.set_title(title, fontsize=9)
    ax.grid(True, color="#e5e5e5", lw=0.6)
axs[0].legend(fontsize=7, loc="upper right", ncol=3)
axs[1].set_xlabel("Time from start of run (min); deploy commands at 10.0 and 11.7 min")
fig.tight_layout()
save(fig, "fig_s1_11_5_deploy_tm")
