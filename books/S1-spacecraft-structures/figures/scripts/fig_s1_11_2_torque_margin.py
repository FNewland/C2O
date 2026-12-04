"""Fig 11.2 -- spring torque against the ECSS-E-ST-33-01 minimum actuation torque over the travel
of the inner and outer hinge lines (ch11_spring_sizing)."""
from _style import C, analysis, plt, save

r = analysis("ch11_spring_sizing")
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True)
for ax, line, title in ((axs[0], "inner", "Inner hinge line (90°)"), (axs[1], "outer", "Outer hinge line (180°)")):
    x = r[line]
    ax.plot(x["theta"], [1e3 * v for v in x["T"]], color=C[0], lw=1.8, label="Spring torque, two springs")
    ax.plot(x["theta"], [1e3 * v for v in x["Tmin"]], color=C[1], lw=1.6, label="$T_{min}$ (ECSS, theoretical factors)")
    ax.plot(x["theta"], [1e3 * v for v in x["resist"]], color=C[6], lw=1.2, ls="--", label="Unfactored resistive torque")
    ax.set_title(title, fontsize=9)
    ax.set_xlabel("Angle travelled (deg)")
    ax.grid(True, color="#e5e5e5", lw=0.6)
    ax.set_ylim(0, 260)
axs[0].set_ylabel("Torque (mN·m)")
axs[0].legend(fontsize=7, loc="upper right")
fig.tight_layout()
save(fig, "fig_s1_11_2_torque_margin")
