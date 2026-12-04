#!/usr/bin/env python3
"""Figure 1.2: EOSAT-1 ground track for one day from T-0, the five stations with their
5-degree-mask visibility circles, and the ocean-current target boxes.

Data: orbit.yaml TLE propagated with sgp4 (WGS-72, as the simulator), TEME -> Earth-fixed
by IAU-82 GMST, WGS-84 geodetic latitude (analysis/ch02_astro.py); stations from
orbit.yaml; boxes from planning/imaging_targets.yaml. No coastlines (no open coastline
data shipped with the volume); meridians and parallels every 30 degrees.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save
import math
from datetime import timedelta
import numpy as np
import yaml
import ch02_astro as A
from matplotlib.patches import Rectangle


def vis_circle(lat0, lon0, h=513.0, mask=5.0, n=181):
    # Earth central angle to the 5-degree elevation horizon for a spacecraft at height h
    re = 6371.0
    eps = math.radians(mask)
    lam = math.acos(re / (re + h) * math.cos(eps)) - eps
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    az = np.linspace(0, 2 * math.pi, n)
    lat = np.arcsin(np.sin(la0) * np.cos(lam) + np.cos(la0) * np.sin(lam) * np.cos(az))
    lon = lo0 + np.arctan2(np.sin(az) * np.sin(lam) * np.cos(la0), np.cos(lam) - np.sin(la0) * np.sin(lat))
    return np.degrees(lat), (np.degrees(lon) + 180) % 360 - 180


def main():
    apply_style()
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg)
    lat, lon = [], []
    for k in range(0, 86400, 30):
        t = t0 + timedelta(seconds=k)
        r, v = A.teme_state(sat, t)
        re, _ = A.teme_to_ecef(r, v, t)
        la, lo, _ = A.ecef_to_geodetic(re)
        lat.append(math.degrees(la)); lon.append(math.degrees(lo))
    lat, lon = np.array(lat), np.array(lon)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    brk = np.where(np.abs(np.diff(lon)) > 180)[0] + 1
    for seg_la, seg_lo in zip(np.split(lat, brk), np.split(lon, brk)):
        ax.plot(seg_lo, seg_la, color=COLORS["accent"], lw=0.9)
    ax.plot(lon[0], lat[0], "o", color=COLORS["accent"], ms=6)
    ax.annotate("T-0", (lon[0], lat[0]), xytext=(6, -12), textcoords="offset points", fontsize=8)
    tg = yaml.safe_load((A.CFG / "planning" / "imaging_targets.yaml").read_text(encoding="utf-8"))
    for T in tg["imaging_targets"]:
        b = T["region"]
        ax.add_patch(Rectangle((b["min_lon"], b["min_lat"]), b["max_lon"] - b["min_lon"],
                               b["max_lat"] - b["min_lat"], fc=COLORS["band_2"], ec=COLORS["accent_2"], lw=0.8, alpha=0.8))
    for gs in cfg["orbit"]["ground_stations"]:
        cl, co = vis_circle(gs["lat_deg"], gs["lon_deg"])
        brk2 = np.where(np.abs(np.diff(co)) > 180)[0] + 1
        for a_, b_ in zip(np.split(cl, brk2), np.split(co, brk2)):
            ax.plot(b_, a_, color=COLORS["accent_3"], lw=0.8, ls="--")
        ax.plot(gs["lon_deg"], gs["lat_deg"], "^", color=COLORS["accent_3"], ms=7)
        ax.annotate(gs["name"], (gs["lon_deg"], gs["lat_deg"]), xytext=(5, 4), textcoords="offset points", fontsize=8)
    ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
    ax.set_xticks(range(-180, 181, 30)); ax.set_yticks(range(-90, 91, 30))
    ax.set_xlabel("Longitude (deg)"); ax.set_ylabel("Geodetic latitude (deg)")
    ax.set_aspect("equal")
    ax.plot([], [], color=COLORS["accent"], label="ground track, 24 h from T-0")
    ax.plot([], [], "^--", color=COLORS["accent_3"], label="station and 5° mask footprint")
    ax.add_patch(Rectangle((0, 0), 0, 0, fc=COLORS["band_2"], ec=COLORS["accent_2"], label="ocean-current target box"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, fontsize=8)
    save(fig, "fig_s5_01_2_groundtrack")


if __name__ == "__main__":
    main()
