"""Fig 10.1: response to a 0.05 deg/s rate kick, simulator against the intended and actual loops."""
import math
import numpy as np
from _s4style import plt, data, save, C
s = data("ch10_sim.json"); d = data("ch10_loop.json")
tr = np.array(s["kick"]["trace"])
fig, ax = plt.subplots(figsize=(7.0, 3.6))
ax.plot(tr[:, 0], tr[:, 1], color=C["accent_2"], lw=1.6, label="Simulator, body Y error")
t = np.linspace(0, 400, 2000); dw = 0.05
for wn, z, col, lab in ((0.040, 0.70, C["grey"], "intended loop: ωn 0.040, ζ 0.70"),
                        (d["NOMINAL"]["w_eff"], d["NOMINAL"]["zeta_eff"], C["accent"], "actual loop: ωn 0.057, ζ 0.49")):
    wd = wn * math.sqrt(1 - z * z)
    ax.plot(t, dw / wd * np.exp(-z * wn * t) * np.sin(wd * t), color=col, ls="--", lw=1.4, label=lab)
ax.axhline(0, color=C["ink"], lw=0.5)
ax.set_xlabel("Time after kick (s)"); ax.set_ylabel("Error about Y (deg)"); ax.legend(fontsize=8)
save(fig, "fig_S4_10_1_kick")
