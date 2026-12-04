"""Fig 11.2: temporal and ensemble statistical interpretations (synthetic illustration)."""
import numpy as np
from _s4style import plt, save, C
rng = np.random.default_rng(11)
t = np.linspace(0, 2, 600)            # orbits
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 3.4), sharey=True, gridspec_kw=dict(width_ratios=[3, 1]))
finals = []
for i in range(8):
    bias = rng.normal(0, 10); amp = rng.uniform(2, 6); ph = rng.uniform(0, 2 * np.pi)
    e = bias + amp * np.sin(2 * np.pi * t + ph) + rng.normal(0, 3, t.size)
    a1.plot(t, e, lw=0.8, color=C["accent"] if i == 0 else C["grey_light"])
    finals.append(e[300])
a1.axvline(t[300], color=C["accent_2"], lw=1)
a1.text(0.03, 28, "temporal: one spacecraft,\nstatistics over time", fontsize=8, color=C["accent"])
a1.text(1.02, -32, "ensemble: many spacecraft\n(or cases) at one time", fontsize=8, color=C["accent_2"])
a1.set_xlabel("Time (orbits)"); a1.set_ylabel("Pointing error (arcsec)")
a2.hist(finals, bins=6, orientation="horizontal", color=C["accent_2"], alpha=0.7)
a2.set_xlabel("Count at the marked time")
fig.tight_layout(); save(fig, "fig_S4_11_2_interpretations")
