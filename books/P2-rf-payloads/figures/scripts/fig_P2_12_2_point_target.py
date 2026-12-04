"""Fig 12.3 -- point-target response from the simulated chirp (range) and
synthetic-aperture phase history (azimuth), ch12_point_target.py."""
from figstyle_ch09_12 import apply_style, save, load_json, C, GREY
import matplotlib.pyplot as plt

apply_style()
d = load_json("ch12_point_target.json"); r = d["results"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for ax, prof, res, lab in ((a1, d["range_profile"], r["range_res_sim_m"], "Slant range (m)"),
                           (a2, d["az_profile"], r["az_res_sim_m"], "Azimuth (m)")):
    ax.plot(prof["x_m"], prof["db"], color=C[0], lw=1.2)
    ax.axhline(-3, color=GREY, lw=0.6, ls=":")
    ax.set_xlim(-8, 8); ax.set_ylim(-40, 2)
    ax.set_xlabel(lab)
    ax.text(-7.5, -6.5, f"$-3$ dB width {res:.2f} m", fontsize=7.5)
a1.set_ylabel("Normalised response (dB)")
fig.tight_layout()
save(fig, "fig_P2_12_2_point_target")
