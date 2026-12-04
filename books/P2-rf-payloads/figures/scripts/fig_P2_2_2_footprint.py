"""Fig 2.1 -- footprint geometry of EOSAT-1 at 513 km (orbit.yaml): slant range,
nadir angle and elevation versus Earth central angle (ground range)."""
import math

import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
lb = S.load_module("ch02_link_budget")
H, RE = lb.H, lb.RE
lam_max = math.acos(RE / (RE + H))
lam = np.linspace(0, lam_max, 500)
a = RE + H
d = np.sqrt(a ** 2 + RE ** 2 - 2 * a * RE * np.cos(lam))
eta = np.degrees(np.arcsin(RE * np.sin(lam) / d))
el = 90 - np.degrees(lam) - eta
fig, ax1 = plt.subplots(figsize=(7.0, 4.0))
gr = RE * lam
ax1.plot(gr, d, color=S.COL["blue"], label="slant range (km)")
ax1.set_xlabel("Ground range from the sub-satellite point (km)")
ax1.set_ylabel("Slant range (km)", color=S.COL["blue"])
ax1.set_xlim(0, 2600); ax1.set_ylim(0, 2800)
ax2 = ax1.twinx()
ax2.plot(gr, el, color=S.COL["orange"], label="elevation at the emitter (deg)")
ax2.plot(gr, eta, color=S.COL["green"], ls="--", label="nadir angle at the satellite (deg)")
ax2.set_ylabel("Angle (deg)"); ax2.set_ylim(0, 95); ax2.spines["right"].set_visible(True); ax2.grid(False)
for e in (10.0, 5.0):
    dd, et, lc = lb.geometry(e)
    ax1.axvline(RE * math.radians(lc), color=S.COL["grey_l"], lw=0.8)
    ax1.text(RE * math.radians(lc) - 15, 150, f"{e:g}° elev.", rotation=90, ha="right", fontsize=7.5, color=S.COL["grey"])
ax1.annotate(f"horizon: {lb.R['footprint']['ground_radius_km']:.0f} km ground range,\n"
             f"{lb.R['footprint']['slant_range_horizon_km']:.0f} km slant, nadir angle "
             f"{lb.R['footprint']['nadir_angle_horizon_deg']:.1f}°",
             xy=(2475, 2608), xytext=(950, 2350), fontsize=7.8, arrowprops=dict(arrowstyle="-", lw=0.6))
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, fontsize=8)
S.save(fig, "fig_P2_2_2_footprint")
