"""Figure 10.1 — The EOSAT-1 ground network (Chapter 10 §10.1, Table 10.1).
Stations and masks: orbit.yaml. Footprints: Earth central angle for a 5 deg mask
at 513 km (orbit.yaml altitude_km). Passes per day: the repository propagator,
48 h from t0, 10 s step, halved, as in NUMBER_LOG.md and Table 10.1. One day of
ground track from t0. Land: Natural Earth 110 m (public domain)."""
import numpy as np
from b2_common import *

NAME = "fig_b2_10_1_station_network"
orbit = load_yaml("orbit.yaml")
lam = footprint_deg(float(orbit["altitude_km"]), 5.0)
p, t0, _ = propagator()
w48 = p.contact_windows(duration_s=48 * 3600, step_s=10)
ppd = {g["name"]: sum(1 for w in w48 if w["gs_name"] == g["name"]) / 2 for g in orbit["ground_stations"]}
TABLE_10_1 = {"Svalbard": 13.0, "Troll": 11.0, "Inuvik": 10.5, "O'Higgins": 8.0, "Iqaluit": 9.0}
assert ppd == TABLE_10_1, ppd
LEOP = {"Iqaluit", "Troll"}
ts, la, lo, ec, _ = ground_track(24, step_s=30)

H = 3.62
fig, ax = canvas(H)
R = 1.25
discs = [(1, 1.32, 2.02, "Northern hemisphere"), (-1, 3.98, 2.02, "Southern hemisphere")]
for pole, cx, cy, ttl in discs:
    draw_polar_base(ax, pole=pole, rmax=90, R=R, cx=cx, cy=cy, grid=(30, 30))
    label(ax, cx, cy + R + 0.06, ttl, fs=FS_SMALL, weight="bold", va="bottom")
    x, y = polar_xy(la, lo, pole=pole, rmax=90, R=R, cx=cx, cy=cy)
    vis = pole * la >= 0
    for seg in split_on_jumps(x, y, 0.25):
        seg = [i for i in seg if vis[i]]
        if len(seg) > 1:
            ax.plot(x[seg], y[seg], color=GREY, lw=0.45, zorder=1.5)
    for g in orbit["ground_stations"]:
        if pole * g["lat_deg"] < 0:
            continue
        lp = g["name"] in LEOP
        cla, clo = small_circle(g["lat_deg"], g["lon_deg"], lam)
        x, y = polar_xy(cla, clo, pole=pole, rmax=90, R=R, cx=cx, cy=cy)
        for pg in ax.fill(x, y, facecolor=ORANGE if lp else BLUE, alpha=0.15, edgecolor=ORANGE if lp else BLUE,
                          lw=1.4 if lp else 0.8, zorder=2):
            pg._no_contain = True
        sx, sy = polar_xy(g["lat_deg"], g["lon_deg"], pole=pole, rmax=90, R=R, cx=cx, cy=cy)
        ax.plot(sx, sy, marker="^", color=ORANGE if lp else BLUE, ms=4.5, zorder=3)
lab = {"Svalbard": (0.10, 0.06, "left"), "Inuvik": (-0.09, 0.10, "right"), "Iqaluit": (-0.10, -0.10, "right"),
       "Troll": (0.10, 0.06, "left"), "O'Higgins": (-0.10, 0.06, "right")}
for g in orbit["ground_stations"]:
    pole, cx, cy, _ = discs[0] if g["lat_deg"] > 0 else discs[1]
    sx, sy = polar_xy(g["lat_deg"], g["lon_deg"], pole=pole, rmax=90, R=R, cx=cx, cy=cy)
    dx, dy, ha = lab[g["name"]]
    label(ax, sx + dx, sy + dy, f"{g['name']}\n{ppd[g['name']]:.1f}/day", fs=FS_SMALL, ha=ha,
          color=ORANGE if g["name"] in LEOP else BLUE, weight="bold", ls=1.0, bg="#f4f7fb")
label(ax, 0.06, 0.30, f"5° visibility footprints ({lam:.1f}° radius) at {orbit['altitude_km']:.0f} km; grey: one day of "
      "ground track", fs=FS_SMALL, ha="left", va="center")
label(ax, 0.06, 0.04, "Orange: the LEOP and commissioning pair (Iqaluit, Troll)", fs=FS_SMALL, ha="left",
      va="bottom", color=ORANGE)
save(fig, NAME)
