"""Orbital lifetime vs altitude for representative ballistic coefficients,
with the FCC 5-year and IADC 25-year post-mission disposal limits (Ch 3 §3.6.4).

Physically based, consistent with Chapter 7 §7.3.3: for a circular orbit drag
removes semi-major axis at da/dt = -sqrt(mu a) rho / B, B = m/(C_D A); the
lifetime is the integral of dh / |da/dt| from the initial altitude down to
180 km (below which re-entry follows within days).  Density: mean solar
activity, log-interpolated between the anchor values below (2.8e-12 kg/m3 at
400 km and 5e-13 at 500 km as in the §7.3.3 worked example).  Solar maximum
shortens these lifetimes, solar minimum lengthens them, by up to ~3-8x.
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, SERIES, save

apply_style()
fig, ax = plt.subplots(figsize=(6.2, 4.4))

MU, RE = 3.986004418e14, 6378.137e3
H_K = np.array([180, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 800, 900, 1000])
RHO_K = np.array([5.5e-10, 2.5e-10, 6.0e-11, 1.9e-11, 7.0e-12, 2.8e-12, 1.2e-12, 5.0e-13,
                  2.3e-13, 1.1e-13, 5.5e-14, 2.9e-14, 9.5e-15, 4.0e-15, 2.0e-15])


def rho(h_km):
    return np.exp(np.interp(h_km, H_K, np.log(RHO_K)))


def lifetime_years(h0_km, B):
    hs = np.linspace(180.0, h0_km, 3000)
    integrand = B / (rho(hs) * np.sqrt(MU * (RE + hs * 1e3)))   # s per metre of altitude
    return np.trapezoid(integrand, hs * 1e3) / 3.156e7


h = np.linspace(250, 1000, 301)
B_values = [15, 30, 60, 120]          # kg/m^2; 60 ≈ 3U (4 kg, 0.03 m², C_D 2.2) and 1U

ax.axhspan(1e-3, 5, color=COLORS["accent_3"], alpha=0.10, lw=0)
ax.axhspan(5, 25, color=COLORS["accent_5"], alpha=0.12, lw=0)
ax.axhspan(25, 1e5, color=COLORS["accent_2"], alpha=0.07, lw=0)

for i, B in enumerate(B_values):
    tau = np.array([lifetime_years(x, B) for x in h])
    ax.semilogy(h, tau, lw=2.0, color=SERIES[i], label=f"B = {B} kg/m²")

ax.axhline(5, color=COLORS["accent_3"], lw=1.4, ls="--", label="FCC 5-year rule")
ax.axhline(25, color=COLORS["accent_2"], lw=1.4, ls="--", label="IADC 25-year rule")

kw = dict(fontsize=9, ha="right", va="center", fontweight="bold", clip_on=True)
ax.text(990, 1.3, "< 5 yr: compliant everywhere", color=COLORS["accent_3"], **kw)
ax.text(990, 11.5, "5–25 yr: IADC only", color="#8a6408", **kw)
ax.text(262, 400, "> 25 yr: active\ndeorbit needed", color=COLORS["accent_2"],
        **{**kw, "ha": "left"})

ax.set_xlabel("Initial circular altitude (km)")
ax.set_ylabel("Natural orbital lifetime (years)")
ax.set_title("Orbital lifetime vs altitude, B = m/(C$_D$A)\n(mean solar activity)", fontsize=11)
ax.set_xlim(250, 1000)
ax.set_ylim(0.01, 1e4)
ax.grid(True, which="major", alpha=0.4)
ax.legend(loc="lower right", fontsize=9, ncol=2, columnspacing=1.0, handlelength=1.8, framealpha=0.9, frameon=True,
          edgecolor="none", facecolor="white")

save(fig, Path(__file__).stem)
