"""Fig 12.3: magnetometer failure during DETUMBLE (simulator)."""
import numpy as np
from _s4style import plt, data, save, C
d = data("ch12_sim.json")["mag_detumble"]
fig, ax = plt.subplots(figsize=(7.0, 3.6))
for key, col, lab in (("healthy", C["accent"], "magnetometer healthy"), ("failed", C["accent_2"], "magnetometer fails at 300 s")):
    tr = np.array(d[key]); ax.plot(tr[:, 0] / 60, tr[:, 1], color=col, label=lab)
ax.axvline(5, color=C["accent_2"], lw=0.8, ls=":")
ax.axhline(0.5, color=C["ink"], lw=0.6); ax.text(0.3, 0.55, "exit guard 0.5 °/s", fontsize=8)
ax.axhline(2.0, color=C["accent_4"], lw=0.6); ax.text(0.3, 2.05, "emergency rate 2 °/s (wheel modes only)", fontsize=8, color=C["accent_4"])
ax.set_ylim(0, 3.2); ax.set_xlabel("Time since DETUMBLE entry (min)"); ax.set_ylabel("Body rate (°/s)")
ax.legend(fontsize=8, loc="upper right")
save(fig, "fig_S4_12_3_mag_fail")
