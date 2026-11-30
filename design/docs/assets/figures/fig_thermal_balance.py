"""Radiative thermal equilibrium — flat-plate orbit-average temperature vs α/ε."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, save

apply_style()
fig, ax = plt.subplots(figsize=(6.0, 4.6))

S0 = 1361
Earth_IR = 240                  # §9.4.2 orbit-average Earth IR
sigma = 5.67e-8
phi_solar = S0 * 0.25      # orbit/attitude-averaged solar flux on a tumbling plate
phi_ir = Earth_IR * 0.5    # one face sees Earth on average


def T_eq(r):
    return ((r * phi_solar + phi_ir) / sigma) ** 0.25 - 273.15


ae = np.linspace(0.05, 7.0, 500)
ax.plot(ae, T_eq(ae), lw=2.4, color=COLORS["accent_2"], label="Sun + Earth IR (LEO orbit-average)")
T_ecl = (phi_ir / sigma) ** 0.25 - 273.15
ax.axhline(T_ecl, color=COLORS["accent"], lw=1.6, ls="--",
           label=f"Eclipse only (no Sun): {T_ecl:.0f} °C")

ax.axhspan(-40, 60, color=COLORS["band"], alpha=0.9, zorder=0)
ax.text(6.9, 55, "typical electronics\noperating band (−40 … +60 °C)", fontsize=8.5,
        color=COLORS["grey"], ha="right", va="top", clip_on=True, linespacing=1.1)

# Coatings of the §9.4.6 table (BOL values): (name, alpha, epsilon, label dx, dy, ha, va, colour)
surfaces = [
    ("White paint (AZ-93)",        0.15, 0.92, 0.15, -27, "left",  "top",    COLORS["accent"]),
    ("Anodised Al",                0.40, 0.80, 0.2, -4,   "left",  "top",    COLORS["accent_6"]),
    ("Black paint (Z306)",         0.96, 0.91, 0.15, -6,  "left",  "top",    COLORS["ink"]),
    ("Alodine on Al",              0.37, 0.14, -0.15, 8,  "right", "bottom", COLORS["accent_4"]),
    ("Polished Al",                0.12, 0.04, 0.15, -8,  "left",  "top",    COLORS["grey"]),
    ("Gold tape (Kapton + VDA)",   0.235, 0.04, -0.15, 8, "right", "bottom", "#8a6408"),
]
for name, a, e, dx, dy, ha, va, color in surfaces:
    r = a / e
    ax.plot(r, T_eq(r), "o", color=color, ms=7, zorder=5)
    ax.text(r + dx, T_eq(r) + dy, f"{name}\nα/ε = {r:.2f}", fontsize=8.5,
            color=color, fontweight="bold", ha=ha, va=va, clip_on=True, linespacing=1.1)

ax.set_xlabel("α / ε  (solar absorptance / IR emittance)")
ax.set_ylabel("Equilibrium temperature (°C)")
ax.set_title("Radiative equilibrium of a flat plate,\nLEO orbit-average", fontsize=11)
ax.set_xlim(0, 7.0)
ax.set_ylim(-110, 220)
ax.grid(True, alpha=0.3)
ax.legend(loc="lower right", fontsize=8.5)
save(fig, Path(__file__).stem)
