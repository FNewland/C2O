"""Fig 9.1 -- Gaussian amplitude and Rayleigh peak distributions, with the 3-sigma convention
and the expected largest peak in 60 s at 300 Hz (ch09_random_response)."""
import numpy as np
from _style import C, analysis, plt, save

p = analysis("ch09_random_response")["we91_peaks_60s_at_fn"]
x = np.linspace(0, 6, 600)
gauss = 2 * np.exp(-x**2 / 2) / np.sqrt(2 * np.pi)     # one-sided |a| / sigma
ray = x * np.exp(-x**2 / 2)
fig, ax = plt.subplots(figsize=(6.8, 3.6))
ax.plot(x, gauss, color=C[0], lw=1.6, label="Instantaneous |acceleration| (Gaussian, one-sided)")
ax.plot(x, ray, color=C[1], lw=1.8, label="Peaks of a narrow-band response (Rayleigh)")
ax.fill_between(x[x >= 3], ray[x >= 3], color=C[1], alpha=0.25, lw=0)
ax.axvline(3, color="#444444", lw=0.8, ls="--")
ax.axvline(p["expected_max_sigma"], color=C[2], lw=1.2, ls="-.")
ax.text(3.05, 0.55, "3σ design convention\n(1.1 % of peaks exceed it)", fontsize=7.5)
ax.text(p["expected_max_sigma"] + 0.05, 0.30, f"expected largest peak\nin 60 s at 300 Hz:\n{p['expected_max_sigma']:.2f}σ", fontsize=7.5, color=C[2])
ax.set_xlabel("Level in multiples of σ")
ax.set_ylabel("Probability density (–)")
ax.set_xlim(0, 6)
ax.set_ylim(0, 0.85)
ax.legend(fontsize=7.5, loc="upper right")
ax.grid(True, which="major", color="#e5e5e5", lw=0.6)
save(fig, "fig_s1_09_1_peaks")
