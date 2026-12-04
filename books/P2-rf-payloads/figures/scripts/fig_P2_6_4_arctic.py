#!/usr/bin/env python3
"""Fig 6.4 -- EOSAT-1 ground track for 24 h around the north pole, Beaufort Sea target and stations
(SGP4 from orbit.yaml via ch05_orbit_util)."""
import math
import numpy as np
import p2style as S
import matplotlib.pyplot as plt
import ch05_orbit_util as u

S.apply()
t = np.arange(0.0, 86400.0, 20.0)
r, _ = u.propagate(t)
lat, lon = u.subpoint(r)
def proj(la, lo):
    rho = 90.0 - np.asarray(la)
    th = np.radians(np.asarray(lo))
    return rho * np.sin(th), -rho * np.cos(th)
fig, ax = plt.subplots(figsize=(5.8, 5.8))
m = lat > 40
x, y = proj(lat, lon)
x = np.where(m, x, np.nan)
y = np.where(m, y, np.nan)
ax.plot(x, y, color=S.COL["blue"], lw=0.8, alpha=0.8)
for la in (50, 60, 70, 80):
    th = np.linspace(0, 2 * np.pi, 361)
    ax.plot((90 - la) * np.sin(th), -(90 - la) * np.cos(th), color=S.COL["grey_l"], lw=0.5)
    ax.text(0, (90 - la) + 0.6, f"{la}°N", fontsize=6.5, color=S.COL["grey"], ha="center")
for lo in range(-180, 180, 30):
    xx, yy = proj([40, 90], [lo, lo])
    ax.plot(xx, yy, color=S.COL["grey_l"], lw=0.5)
    tx, ty = proj(37, lo)
    ax.text(tx, ty, f"{lo}°", fontsize=6.5, color=S.COL["grey"], ha="center", va="center")
tla, tlo = 70.0, -135.0
lam = math.degrees(math.acos(6371.0 / (6371.0 + 513.0)))
az = np.linspace(0, 2 * np.pi, 361)
# small circle of radius lam around the target
la1, lo1 = math.radians(tla), math.radians(tlo)
cl = np.arcsin(np.sin(la1) * np.cos(math.radians(lam)) + np.cos(la1) * np.sin(math.radians(lam)) * np.cos(az))
clo = lo1 + np.arctan2(np.sin(az) * np.sin(math.radians(lam)) * np.cos(la1), np.cos(math.radians(lam)) - np.sin(la1) * np.sin(cl))
cx, cy = proj(np.degrees(cl), np.degrees(clo))
ax.plot(cx, cy, color=S.COL["orange"], lw=1.2, label="Visibility circle of the target (0° elevation)")
tx, ty = proj(tla, tlo)
ax.plot(tx, ty, "*", color=S.COL["orange"], ms=11, label="Target, 70°N 135°W")
for s in u.ORBIT["ground_stations"]:
    if s["lat_deg"] > 0:
        sx, sy = proj(s["lat_deg"], s["lon_deg"])
        ax.plot(sx, sy, "^", color=S.COL["green"], ms=6)
        ax.text(sx + 1, sy + 1, s["name"], fontsize=7)
ax.plot([], [], "^", color=S.COL["green"], label="Northern ground stations")
ax.set_aspect("equal")
ax.set_xlim(-52, 52)
ax.set_ylim(-52, 52)
ax.axis("off")
ax.legend(fontsize=7.2, loc="lower left")
S.save(fig, "fig_P2_6_4_arctic")
