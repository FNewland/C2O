"""Fig 6.2 Container monitoring trace for a road-air-road shipment. SYNTHETIC data, generated here with a fixed seed;
it illustrates what a logger records and how limits are applied. It is not a measurement."""
import numpy as np
import matplotlib.pyplot as plt
from _v1b_style import apply, save, INK, BLUE, ORANGE, GREEN, GREY, RED, BAND
apply()
rng = np.random.default_rng(7)
t = np.linspace(0, 48, 48 * 60)
T = 21 + 1.5 * np.sin(2 * np.pi * t / 24) + 0.2 * rng.standard_normal(t.size)
air = (t > 14) & (t < 26)
T[air] -= 7 * (1 - np.exp(-(t[air] - 14) / 2.0))
T[t >= 26] -= 7 * np.exp(-(t[t >= 26] - 26) / 2.0) * (1 - np.exp(-12 / 2.0))
RH = 8 + 1.5 * rng.standard_normal(t.size) * 0.3 + 0.08 * t
shock_t = np.array([1.2, 3.5, 13.8, 14.1, 26.3, 26.6, 40.2, 46.9])
shock_a = np.array([2.1, 3.4, 4.8, 2.2, 6.3, 2.7, 1.9, 2.4])
fig, ax = plt.subplots(3, 1, figsize=(7.2, 5.0), sharex=True)
ax[0].plot(t, T, color=BLUE, lw=0.8); ax[0].axhspan(15, 25, color=BAND, lw=0)
ax[0].set_ylabel("Temperature (°C)"); ax[0].text(0.5, 24.0, "limit band 15–25 °C", fontsize=7, color=BLUE)
ax[0].text(27.5, 13.2, "air leg: container cools below 15 °C", fontsize=7, color=GREY)
ax[1].plot(t, RH, color=GREEN, lw=0.8); ax[1].axhline(30, color=RED, lw=1, ls="--")
ax[1].set_ylabel("RH in container (%)"); ax[1].set_ylim(0, 35); ax[1].text(0.5, 31.5, "upper limit with dry-N₂ purge (assumed 30 %)", fontsize=7, color=RED)
ax[2].vlines(shock_t, 0, shock_a, color=ORANGE, lw=1.5); ax[2].axhline(5, color=RED, lw=1, ls="--")
ax[2].set_ylabel("Shock peak (g)"); ax[2].set_ylim(0, 8); ax[2].set_xlabel("Elapsed time (h)")
ax[2].text(26.9, 6.5, "6.3 g at airport transfer exceeds 5 g alarm: inspect, review logger", fontsize=7, color=INK)
ax[0].set_title("SYNTHETIC illustration (not measured data)", fontsize=8, color=GREY, loc="left")
fig.align_ylabels(ax)
save(fig, "fig_v1_06_2_transport_log")
