"""ch04_sgp4_pass: SGP4 prediction from the TLE of Fig. 4.5, T-MicroSat-2 over Cambridge, Ontario, 5 Oct 2026 (Fig. 4.10).
Own TEME->ECEF (GMST) and topocentric transform (orb.py), station 43.3616 N, 80.3144 W, 300 m (approximate).
Reproduces the caption: closest approach 19:43:03 UTC, max elevation 76.9 deg, 11.6 min, 525 km, +9.51/-9.49 kHz."""
import numpy as np
from sgp4.api import jday
from orb import *
# --- series style (Signals from Orbit, open space book series) ---
import os, sys, logging
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # silence DejaVu "semibold" fallback notes
sys.path.insert(0, "tools")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sfo_series_style import *          # Montserrat (+DejaVu fallback), series palette, print sizes
W = 4.43                                 # text width, in
OUT = os.path.dirname(os.path.abspath(__file__))
GREEN, BLUE = COLORS["accent_3"], COLORS["accent_4"]   # extra series colours (green, purple)
def setup():
    apply_style()
    plt.rcParams.update({"figure.constrained_layout.use": True, "figure.constrained_layout.h_pad": 0.03,
        "figure.constrained_layout.w_pad": 0.03, "axes.titlepad": 4, "axes.labelpad": 2,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5,
        "legend.handlelength": 1.6, "legend.borderaxespad": 0.3, "axes.titlecolor": INK})
def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=300)   # no bbox tight: keeps the exact 4.43 in width
    plt.close(fig)
setup()
# --- end series style ---
setup()
lat, lon, alt = 43.3616, -80.3144, 0.30
jd0, fr0 = jday(2026, 10, 5, 19, 30, 0)
t = np.arange(0, 1800, 0.5); R, V, _ = teme_ecef(np.full_like(t, jd0), fr0 + t/86400)
az, el, rng, rr = topo(lat, lon, alt, R, V)
vis = el >= 0; k = np.argmax(el); tc = t[k]
tm = (t - tc)/60; fD = -401.025e6*rr/299792.458
print(f"TCA {19}:{30 + int(tc//60)}:{tc%60:.0f}  max el {el[k]:.1f}  dur {vis.sum()*0.5/60:.1f} min  min range {rng[vis].min():.0f}  Doppler {fD[vis].max()/1e3:+.2f} {fD[vis].min()/1e3:+.2f}")
fig = plt.figure(figsize=(W, 2.9))
gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.25])
ax0 = fig.add_subplot(gs[:, 0], projection="polar")
ax0.set_theta_zero_location("N"); ax0.set_theta_direction(-1)
ax0.plot(np.radians(az[vis]), 90 - el[vis], color=TEAL)
i0, i1 = np.flatnonzero(vis)[[0, -1]]
ax0.plot(np.radians(az[i0]), 90 - el[i0], "o", color=TEAL, ms=4.5); ax0.plot(np.radians(az[i1]), 90 - el[i1], "s", color=MAG, ms=4.5)
ax0.set_ylim(0, 90); ax0.set_yticks([30, 60]); ax0.set_yticklabels(["60°", "30°"], fontsize=7.5)
ax0.set_xticks(np.radians([0, 90, 180, 270])); ax0.set_xticklabels(["N", "E", "S", "W"], fontsize=7.5)
ax0.tick_params(pad=1); ax0.grid(color=LIGHT, lw=0.5)
ax0.set_title("Sky track (○ rise, □ set)", fontsize=7.5)
a1 = fig.add_subplot(gs[0, 1]); a1.plot(tm[vis], el[vis], color=TEAL); a1.set_ylabel("elevation\n(deg)", color=TEAL)
a1b = a1.twinx(); a1b.plot(tm[vis], rng[vis], color=ORANGE); a1b.set_ylabel("range (km)", color=ORANGE)
a1b.spines["right"].set_visible(True); a1b.grid(False)
a2 = fig.add_subplot(gs[1, 1], sharex=a1); a2.plot(tm[vis], fD[vis]/1e3, color=MAG); a2.set_ylabel("Doppler at\n401.025 MHz (kHz)")
a2.set_xlabel("minutes from closest approach"); a2.set_xticks([-5, 0, 5]); plt.setp(a1.get_xticklabels(), visible=False)
save(fig, "ch04_sgp4_pass")
print("rise az", az[i0], "set az", az[i1])
