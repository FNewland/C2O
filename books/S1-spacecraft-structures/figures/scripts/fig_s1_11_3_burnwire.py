"""Fig 11.3 -- mid-length temperature of the nichrome burn wire for three driver currents
(1-D transient model, ch11_burnwire), with the assumed cutting temperature."""
from _style import C, analysis, plt, save

r = analysis("ch11_burnwire")
fig, ax = plt.subplots(figsize=(6.4, 3.5))
for (k, v), c in zip(r["fd"].items(), (C[0], C[1], C[2])):
    ax.plot(v["hist_t"], v["hist_T"], color=c, lw=1.6, label=f"{k.replace('A', ' A')}: reaches {r['inputs']['T_cut']:.0f} °C at {v['t_cut_s']:.2f} s")
ax.axhline(r["inputs"]["T_cut"], color="#444444", ls="--", lw=0.8)
ax.set_xlabel("Time after switch-on (s)")
ax.set_ylabel("Wire mid-length temperature (°C)")
ax.set_xlim(0, 3)
ax.set_ylim(0, 700)
ax.legend(fontsize=7.5, loc="lower right")
ax.grid(True, color="#e5e5e5", lw=0.6)
save(fig, "fig_s1_11_3_burnwire")
