"""Fig 9.1: body-rate magnitude during B-dot detumble from 14 deg/s."""
import math
import numpy as np
from _s4style import plt, data, save, C
b = data("ch09_bdot.json"); s = data("ch09_sim_bdot.json")
fig, ax = plt.subplots(figsize=(7.2, 4.0))
tr = np.array(b["rk4_stowed"]["trace"])
ax.plot(tr[:, 0] / 60, tr[:, 1], color=C["accent"], label="Independent rigid-body model, ideal B-dot")
ax.plot(tr[:, 0] / 60, tr[:, 2], color=C["accent"], lw=1.0, ls=":", label="Same run, rate component along B")
tn = np.array(b["rk4_stowed_sensor"]["trace"])
ax.plot(tn[:, 0] / 60, tn[:, 1], color=C["accent_3"], lw=1.2, label="Same model with the simulator's sensor pipeline")
run = next(r for r in s["runs"] if "trace" in r)
st = np.array(run["trace"])
ax.plot(st[:, 0] / 60, st[:, 1], color=C["accent_2"], lw=1.4, label="EOSAT-1 simulator (seed 1, phase 0)")
cf = b["cf_stowed"]
t1 = np.linspace(0, cf["t_sat"], 50); w1 = 14 - (14 - cf["w_sat_dps"]) * t1 / cf["t_sat"]
t2 = np.linspace(0, cf["t_lin"], 100); w2 = cf["w_sat_dps"] * np.exp(-t2 / cf["tau"])
ax.plot(np.r_[t1, cf["t_sat"] + t2] / 60, np.r_[w1, w2], color=C["grey"], ls="--", lw=1.4,
        label="Closed form (saturated, then exponential)")
ax.axhline(0.5, color=C["ink"], lw=0.8)
ax.text(1, 0.56, "DETUMBLE exit, 0.5 °/s for 30 s", fontsize=8)
ax.set_yscale("log"); ax.set_ylim(0.1, 20); ax.set_xlim(0, 80)
ax.set_xlabel("Time since DETUMBLE entry (min)"); ax.set_ylabel("Body rate (°/s)")
ax.legend(fontsize=7.5, loc="upper right")
save(fig, "fig_S4_09_1_detumble")
