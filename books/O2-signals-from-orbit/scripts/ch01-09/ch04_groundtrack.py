"""ch04_groundtrack: three orbits of T-MicroSat-2 from 5 Oct 2026 00:00 UTC, SGP4 with the CelesTrak TLE of Fig. 4.5
(Fig. 4.4). Station footprints (0 deg and 10 deg masks) drawn as small circles of the central angles in the text
(22.4 deg = 2487 km, 14.4 deg = 1601 km at 518 km). Equator crossings (ascending) marked."""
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
lat0, lon0 = 43.3616, -80.3144
RE, h = 6371.0, 518.2
jd0, fr0 = jday(2026, 10, 5, 0, 0, 0)
T = 3*86400/15.18257310
t = np.arange(0, T, 5.0); R, V, _ = teme_ecef(np.full_like(t, jd0), fr0 + t/86400)
la, lo = subpoint(R)
def lam(emin): e = np.radians(emin); return np.arccos(RE*np.cos(e)/(RE + h)) - e
def circle(g):
    b = np.linspace(0, 2*np.pi, 361); p1 = np.radians(lat0); l1 = np.radians(lon0)
    p2 = np.arcsin(np.sin(p1)*np.cos(g) + np.cos(p1)*np.sin(g)*np.cos(b))
    l2 = l1 + np.arctan2(np.sin(b)*np.sin(g)*np.cos(p1), np.cos(g) - np.sin(p1)*np.sin(p2))
    return np.degrees(p2), (np.degrees(l2) + 180) % 360 - 180
fig, ax = plt.subplots(figsize=(W, 2.75))
br = np.flatnonzero(np.abs(np.diff(lo)) > 180) + 1
for s in np.split(np.arange(len(t)), br): ax.plot(lo[s], la[s], color=TEAL, lw=1.1)
asc = np.flatnonzero((la[:-1] < 0) & (la[1:] >= 0))
ax.plot(lo[asc], np.zeros(len(asc)), "o", color=MAG, ms=3.5)
d = np.diff(lo[asc]); print("ascending node longitudes", np.round(lo[asc], 1), "spacing", np.round((d + 180) % 360 - 180, 1))
for emin, ls in [(0, "-"), (10, "--")]:
    g = lam(emin); cl, co = circle(g)
    ax.plot(co, cl, ls, color=ORANGE, lw=1.0, label=f"satellite above {emin}° ({ {0: 2487, 10: 1601}[emin] } km radius)")   # text values; computed 2486.8 / 1600.5 km
    print(emin, np.degrees(g), g*RE)
ax.plot(lon0, lat0, "*", color=MAG, ms=8, label="station, Cambridge, Ontario")
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90); ax.set_xticks(range(-180, 181, 60)); ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("longitude (deg)"); ax.set_ylabel("latitude (deg)")
ax.set_title("T-MicroSat-2, three orbits from 5 Oct 2026 00:00 UTC")
fig.legend(loc="outside lower center", ncol=2, fontsize=7, columnspacing=1.0, handlelength=1.6)
save(fig, "ch04_groundtrack")
