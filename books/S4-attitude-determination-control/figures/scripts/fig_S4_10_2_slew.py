"""Fig 10.2: 120 deg acquisition with the rate cap, and a 30 deg slew (simulator)."""
import numpy as np
from _s4style import plt, data, save, C
s = data("ch10_sim.json")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 3.6))
tr = np.array(s["acq"]["trace"])
a1.plot(tr[:, 0], tr[:, 1], color=C["accent"], label="pointing error (deg)")
a1b = a1.twinx(); a1b.plot(tr[:, 0], tr[:, 2], color=C["accent_2"], lw=1.3, label="rate relative to reference (°/s)")
a1b.axhline(0.5, color=C["accent_2"], lw=0.6, ls=":"); a1b.set_ylim(0, 1.2); a1b.set_ylabel("Rate (°/s)", color=C["accent_2"])
a1b.grid(False)
a1.set_xlabel("Time (s)"); a1.set_ylabel("Error (deg)", color=C["accent"]); a1.set_title("120° acquisition, NOMINAL", fontsize=10)
tr = np.array(s["slew"]["trace"])
a2.plot(tr[:, 0], tr[:, 1], color=C["accent"]); a2b = a2.twinx(); a2b.plot(tr[:, 0], tr[:, 2], color=C["accent_2"], lw=1.3)
a2b.set_ylim(0, 1.2); a2b.grid(False); a2b.set_ylabel("Body rate (°/s)", color=C["accent_2"])
a2.set_xlim(0, 200); a2.set_xlabel("Time (s)"); a2.set_ylabel("Angle to target (deg)", color=C["accent"])
a2.set_title("30° slew about Y at 0.5 °/s", fontsize=10)
fig.tight_layout()
save(fig, "fig_S4_10_2_slew")
