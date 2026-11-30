"""Pass-elevation profile — illustrative high-latitude S-band pass for a 450 km SSO.

Spherical-Earth geometry (Earth rotation neglected): with rho = R_E/(R_E+h), the
Earth central angle to a point seen at elevation e is lam(e) = acos(rho cos e) - e;
a pass whose closest approach is at central angle lam_min (peak elevation 60°)
has cos lam(t) = cos lam_min cos(n t), n = 2 pi / T.  For 450 km this gives an
8.5 min pass between the 5° masks and ~2.9 min above 30°.
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, save

apply_style()

RE, MU, H = 6378.137, 398600.4418, 450.0
r = RE + H
rho = RE / r
T = 2 * np.pi * np.sqrt(r**3 / MU) / 60.0          # period, min
PEAK, MASK = 60.0, 5.0


def lam_of_elev(e_deg):
    e = np.radians(e_deg)
    return np.arccos(rho * np.cos(e)) - e


def elev_of_lam(lam):
    return np.degrees(np.arctan2(np.cos(lam) - rho, np.sin(lam)))


lam_min = lam_of_elev(PEAK)
half = np.arccos(np.cos(lam_of_elev(MASK)) / np.cos(lam_min)) / (2 * np.pi) * T   # min
duration = 2 * half
t = np.linspace(0, duration, 600)
lam = np.arccos(np.cos(lam_min) * np.cos(2 * np.pi * (t - half) / T))
elev = elev_of_lam(lam)

fig, ax = plt.subplots(figsize=(6.0, 3.9))
ax.plot(t, elev, lw=2.4, color=COLORS["accent"])
ax.fill_between(t, 0, elev, alpha=0.12, color=COLORS["accent"])

hi = elev >= 30
half30 = np.arccos(np.cos(lam_of_elev(30)) / np.cos(lam_min)) / (2 * np.pi) * T
ax.fill_between(t[hi], 0, elev[hi], color=COLORS["accent_3"], alpha=0.25)
ax.annotate("", xy=(half - half30, 24), xytext=(half + half30, 24),
            arrowprops=dict(arrowstyle="<->", color=COLORS["accent_3"], lw=1.2))
ax.text(half, 20.5, f"≥ 30°: high-rate\ndownlink, {2 * half30:.1f} min", ha="center", va="top",
        fontsize=9, color="#1b5e20", fontweight="bold", linespacing=1.1,
        bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5), zorder=4)

ax.axhline(MASK, color=COLORS["grey"], lw=0.9, ls=":")
ax.text(duration / 2, MASK + 1.0, "minimum elevation mask 5°", ha="center", va="bottom",
        fontsize=9, color=COLORS["grey"], clip_on=True,
        bbox=dict(fc="white", ec="none", alpha=0.85, pad=1), zorder=4)


def mark(t_val, label, ha):
    ax.axvline(t_val, color=COLORS["ink"], ls=":", lw=0.9)
    ax.text(t_val, PEAK + 7, label, ha=ha, va="bottom", fontsize=9,
            color=COLORS["ink"], fontweight="bold",
            bbox=dict(fc="white", ec="none", pad=1.5), clip_on=True)


mark(0.0, "AOS", "left")
mark(half, "TCA", "center")
mark(duration, "LOS", "right")

ax.set_xlabel("Time from AOS (min)")
ax.set_ylabel("Elevation (deg)")
ax.set_xlim(-0.4, np.ceil(duration) + 0.1)
ax.set_ylim(0, PEAK * 1.25)
ax.set_title(f"S-band pass, high-latitude station, 450 km SSO\n"
             f"(peak 60°, {duration:.1f} min above the 5° mask)", fontsize=11)

save(fig, Path(__file__).stem)
