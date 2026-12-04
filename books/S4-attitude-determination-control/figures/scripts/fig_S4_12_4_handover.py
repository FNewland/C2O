"""Fig 12.4: FINE_POINT over two orbits with a 45 deg star-tracker sun exclusion (simulator)."""
import numpy as np
from _s4style import plt, data, save, C
d = data("ch12_sim.json")
fig, axs = plt.subplots(3, 1, figsize=(7.4, 6.0), sharex=True)
for key, col, lab in (("st45_1", C["accent_2"], "ST1 (zenith) selected"), ("st45_2", C["accent"], "ST2 (canted) selected")):
    tr = np.array(d[key]["trace"]); t = (tr[:, 0] - tr[0, 0]) / 60
    axs[0].step(t, tr[:, 1], where="post", color=col, label=lab)
    axs[1].semilogy(t, tr[:, 3], color=col)
    axs[2].semilogy(t, np.maximum(tr[:, 4], 1e-3), color=col)
tr = np.array(d["st45_1"]["trace"]); t = (tr[:, 0] - tr[0, 0]) / 60
blind = tr[:, 2] == 3
for a in axs:
    a.fill_between(t, 0, 1, where=blind, transform=a.get_xaxis_transform(), color=C["band_2"], step="post")
axs[0].set_yticks([4, 5, 8]); axs[0].set_yticklabels(["NOMINAL", "FINE", "ECLIPSE"]); axs[0].legend(fontsize=8, loc="center right")
axs[1].set_ylabel("Knowledge 3σ (deg)"); axs[2].set_ylabel("Pointing error (deg)")
axs[2].axhline(0.05, color=C["ink"], lw=0.6)
axs[2].set_xlabel("Time (min); shaded: ST1 blinded by the Sun inside 45°")
save(fig, "fig_S4_12_4_handover")
