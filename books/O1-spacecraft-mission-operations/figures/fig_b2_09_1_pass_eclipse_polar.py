"""Figure 9.1 — Pass and eclipse geometry for one EOSAT-1 revolution (Chapter 9
§9.4), seen from above the North Pole (left) and the South Pole (right).
Ground track, eclipse flag and passes from the repository propagator (orbit.yaml
TLE, stations, 5 deg masks); one period (1440 / 15.24 min) starting 20 Aug 2026
19:58 UTC, chosen because it holds an Inuvik and a Svalbard pass. Visibility
circles: Earth central angle for a 5 deg mask at the 513 km mean altitude.
Land: Natural Earth 110 m (public domain). Azimuthal equidistant, to the equator."""
import numpy as np
from b2_common import *

NAME = "fig_b2_09_1_pass_eclipse_polar"
orbit = load_yaml("orbit.yaml")
period_s = 86400.0 / float(orbit["tle_line2"][52:63])
start = 7 * 3600 + 58 * 60
ts, la, lo, ec, t0 = ground_track(period_s / 3600, step_s=20, start_offset_s=start)
p, _, _ = propagator()
wins = [w for w in p.contact_windows(duration_s=24 * 3600, step_s=10)
        if start <= (iso(w["aos"]) - t0).total_seconds() <= start + period_s]
lam = footprint_deg(float(orbit["altitude_km"]), 5.0)

H = 4.10
fig, ax = canvas(H)
R = 1.22
discs = [(1, 1.30, 2.62, "North Pole view"), (-1, 4.00, 2.62, "South Pole view")]
for pole, cx, cy, ttl in discs:
    draw_polar_base(ax, pole=pole, rmax=90, R=R, cx=cx, cy=cy, grid=(30, 30))
    label(ax, cx, cy + R + 0.06, ttl, fs=FS_SMALL, weight="bold", va="bottom")
    for g in orbit["ground_stations"]:
        if pole * g["lat_deg"] < 0:
            continue
        cla, clo = small_circle(g["lat_deg"], g["lon_deg"], lam)
        x, y = polar_xy(cla, clo, pole=pole, rmax=90, R=R, cx=cx, cy=cy)
        for pg in ax.fill(x, y, facecolor=BLUE, alpha=0.12, edgecolor=BLUE, lw=0.8, zorder=1):
            pg._no_contain = True
        sx, sy = polar_xy(g["lat_deg"], g["lon_deg"], pole=pole, rmax=90, R=R, cx=cx, cy=cy)
        ax.plot(sx, sy, marker="^", color=BLUE, ms=4, zorder=3)
    x, y = polar_xy(la, lo, pole=pole, rmax=90, R=R, cx=cx, cy=cy)
    vis = pole * la >= 0
    for seg in split_on_jumps(x, y, 0.25):
        seg = [i for i in seg if vis[i]]
        if len(seg) < 2:
            continue
        xs, ys, es = x[seg], y[seg], ec[seg]
        ax.plot(xs, ys, color=GOLD, lw=1.6, zorder=2, solid_capstyle="butt")
        ax.plot(xs, np.ma.masked_where(~es, ys), color=INK, lw=2.4, zorder=2.1, solid_capstyle="butt")
    for w in wins:
        for key in ("aos", "los"):
            s = p.propagate_to(iso(w[key]))
            if pole * s.lat_deg < 0:
                continue
            px, py = polar_xy(s.lat_deg, s.lon_deg, pole=pole, rmax=90, R=R, cx=cx, cy=cy)
            ax.plot(px, py, marker="o", ms=3.0, color=ORANGE, zorder=4)
lab = {"Svalbard": (0.10, 0.06, "left"), "Inuvik": (-0.08, 0.10, "right"), "Iqaluit": (-0.10, -0.08, "right"),
       "Troll": (0.10, 0.04, "left"), "O'Higgins": (-0.10, 0.04, "right")}
for g in orbit["ground_stations"]:
    pole, cx, cy, _ = discs[0] if g["lat_deg"] > 0 else discs[1]
    sx, sy = polar_xy(g["lat_deg"], g["lon_deg"], pole=pole, rmax=90, R=R, cx=cx, cy=cy)
    dx, dy, ha = lab[g["name"]]
    t = label(ax, sx + dx, sy + dy, g["name"], fs=FS_SMALL, ha=ha, color=BLUE, weight="bold")
# legend and note (bottom left)
ly = 0.95
line(ax, [0.10, 0.38], [ly, ly], color=GOLD, lw=1.6)
label(ax, 0.43, ly, "sunlit", fs=FS_SMALL, ha="left")
line(ax, [0.10, 0.38], [ly - 0.18, ly - 0.18], color=INK, lw=2.4)
label(ax, 0.43, ly - 0.18, "eclipse", fs=FS_SMALL, ha="left")
ax.plot([0.24], [ly - 0.36], marker="o", ms=3.0, color=ORANGE)
label(ax, 0.43, ly - 0.36, "AOS / LOS", fs=FS_SMALL, ha="left")
ax.add_patch(Circle((0.24, ly - 0.54), 0.06, facecolor=BLUE, alpha=0.12, edgecolor=BLUE, lw=0.8))
label(ax, 0.43, ly - 0.54, f"5° visibility circle ({lam:.1f}°)", fs=FS_SMALL, ha="left")
label(ax, 0.10, 1.22, f"One revolution ({period_s / 60:.1f} min) from "
      f"{(t0 + timedelta(seconds=start)):%d %b %Y %H:%M} UTC", fs=FS_SMALL, ha="left", va="center")

# inset: Svalbard pass elevation
sv = next(w for w in wins if w["gs_name"] == "Svalbard")
p1, _, _ = propagator(stations=["Svalbard"])
a_, b_ = iso(sv["aos"]), iso(sv["los"])
tt = np.arange(-30, (b_ - a_).total_seconds() + 31, 5.0)
el = [p1.station_geometry_at(a_ + timedelta(seconds=float(t)), "Svalbard")["elevation_deg"] for t in tt]
ia = fig.add_axes([0.62, 0.105, 0.35, 0.17])
ia.plot(tt / 60, el, color=BLUE, lw=1.2)
ia.axhline(5, color=GREY, lw=0.7, ls="--")
ia.axhline(10, color=GREEN, lw=0.7, ls="--")
ia.set_ylim(0, max(el) + 4)
ia.set_xlim(tt[0] / 60, tt[-1] / 60)
ia.tick_params(labelsize=FS_SMALL, length=2)
ia.set_xlabel("minutes from AOS", fontsize=FS_SMALL, labelpad=1)
ia.set_ylabel("elev. (°)", fontsize=FS_SMALL, labelpad=1)
ia.grid(False)
ia.text(0.0, 1.04, f"Svalbard pass, max {sv['max_elevation_deg']:.0f}°\n(dashed: 10° gate, 5° mask)",
        fontsize=FS_SMALL, transform=ia.transAxes, ha="left", va="bottom", linespacing=1.05)
save(fig, NAME)
