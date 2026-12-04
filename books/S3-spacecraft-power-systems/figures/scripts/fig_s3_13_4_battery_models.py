#!/usr/bin/env python3
"""Figure 13.4 -- battery terminal voltage from three models driven by the same
simulator power profile: (a) one nominal orbit, (b) the unshed worst profile
until the 28.4 V flag. Data: out/ch13_battery_models.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch13_battery_models.json")["traces"]
fig, (a, b) = plt.subplots(2, 1, figsize=(6.8, 5.6))
n = d["nominal"]; t = np.array(n["t_s"]) / 60
T = 5669.29 / 60
m = (t >= 2 * T) & (t < 3 * T)
ecl = np.array(n["ecl"])
for ax, tt, e in ((a, t[m] - 2 * T, ecl[m]),):
    ax.fill_between(tt, 31, 34, where=e > 0, color="#eeeeee", step="mid", label="eclipse")
a.plot(t[m] - 2 * T, np.array(n["sim_v"])[m], color=C[6], lw=0.8, label="simulator (with its noise)")
a.plot(t[m] - 2 * T, np.array(n["S_v"])[m], color=C[1], label="S: energy bucket (replica)")
a.plot(t[m] - 2 * T, np.array(n["E_v"])[m], color=C[0], label="E: ECM, R0 0.32 + RC")
a.plot(t[m] - 2 * T, np.array(n["E0_v"])[m], color=C[2], ls="--", label="E0: ECM, R 0.05, no RC")
a.set_ylim(31.6, 33.8); a.set_xlim(0, T)
a.set_ylabel("battery voltage (V)"); a.set_xlabel("time in orbit 3 (min)")
a.set_title("(a) nominal profile, EOL, worst-generation day", loc="left"); a.legend(fontsize=7, ncol=2, loc="lower left")
w = d["worst"]; t = np.array(w["t_s"]) / 3600
k = t <= 10.5
b.plot(t[k], np.array(w["S_v"])[k], color=C[1], lw=1.0, label="S")
b.plot(t[k], np.array(w["E_v"])[k], color=C[0], lw=1.0, label="E")
b.plot(t[k], np.array(w["E0_v"])[k], color=C[2], lw=1.0, ls="--", label="E0")
b.axhline(28.4, color="black", lw=0.8); b.text(0.1, 28.45, "UV flag 28.4 V", fontsize=7.5)
b.set_ylim(26.5, 34.0)
b.set_ylabel("battery voltage (V)"); b.set_xlabel("time (h)")
b.set_title("(b) worst profile with load shed disabled", loc="left"); b.legend(fontsize=7.5, ncol=3, loc="upper right")
fig.tight_layout()
save(fig, "fig_s3_13_4_battery_models")
