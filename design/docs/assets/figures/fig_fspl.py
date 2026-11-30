"""Free-space path loss vs slant range, multiple bands."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, SERIES, save

apply_style()
fig, ax = plt.subplots(figsize=(5.3, 4.0))

c = 3e8
bands = {
    "VHF (150 MHz)":    0.150e9,
    "UHF (435 MHz)":    0.435e9,
    "S-band (2.2 GHz)": 2.2e9,
    "X-band (8.0 GHz)": 8.0e9,
    "Ka-band (26 GHz)": 26.0e9,
}
d = np.linspace(100, 40000, 800) * 1e3   # m

for i, (name, f) in enumerate(bands.items()):
    lam = c / f
    FSPL = 20 * np.log10(4 * np.pi * d / lam)
    ax.plot(d / 1e3, FSPL, lw=2.0, color=SERIES[i], label=name)

for ds, label in [(1000, "1000 km LEO slant"), (2200, "polar pass, low elevation"),
                  (35786, "GEO (zenith)")]:
    ax.axvline(ds, color=COLORS["grey_light"], lw=0.9, ls=":")
    right = ds > 20000           # keep the GEO label inside the axes
    ax.text(ds / 1.04 if right else ds * 1.05, 87, label, rotation=90, fontsize=8.5, va="bottom",
            ha="right" if right else "left", color=COLORS["grey"], clip_on=True, zorder=5,
            bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))

ax.set_xlabel("Slant range (km, log)")
ax.set_ylabel("Free-space path loss (dB)")
ax.set_xscale("log")
ax.set_xlim(100, 40000)
ax.set_ylim(85, 235)
ax.grid(True, which="both", alpha=0.3)
ax.set_title("Free-space path loss vs slant range\nacross frequency bands", fontsize=10.5)
ax.legend(loc="upper left", fontsize=8.5)
save(fig, Path(__file__).stem)
