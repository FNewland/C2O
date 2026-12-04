"""Fig 11.4 -- deployment of one wing: inner and outer hinge angles against time, with and
without friction and harness torque (ch11_deploy_dynamics)."""
from _style import C, analysis, plt, save

r = analysis("ch11_deploy_dynamics")
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for key, ls, lab in (("friction", "-", "with friction and harness"), ("no_friction", ":", "no friction")):
    x = r[key]
    ax.plot(x["t"], x["q1_deg"], color=C[0], ls=ls, lw=1.6, label=f"Inner, travelled ({lab})")
    ax.plot(x["t"], [180 - p for p in x["psi_deg"]], color=C[1], ls=ls, lw=1.6, label=f"Outer, travelled ({lab})")
ax.axhline(90, color="#999999", lw=0.6)
ax.axhline(180, color="#999999", lw=0.6)
ax.set_xlabel("Time after release (s)")
ax.set_ylabel("Hinge angle travelled (deg)")
ax.set_xlim(0, 0.75)
ax.set_ylim(0, 190)
ax.legend(fontsize=7, loc="upper left")
ax.grid(True, color="#e5e5e5", lw=0.6)
save(fig, "fig_s1_11_4_deploy_time")
