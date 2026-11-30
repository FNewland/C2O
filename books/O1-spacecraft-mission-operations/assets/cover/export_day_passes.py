#!/usr/bin/env python3
"""Export one day of EOSAT-1 passes for the Book 2 cover (day_passes.json).

Run from anywhere with the simulator packages on the path, e.g.

    PYTHONPATH=$(ls -d ../../../../../sim/packages/*/src | paste -sd:) python3 export_day_passes.py

Uses the simulator's own SGP4 propagator through ops_book/figures/b2_common.py,
from the orbit.yaml TLE and epoch: contact windows for all five stations, the
eclipse flag every 20 s, and az/el tracks of every Svalbard pass.
"""
import json
import sys
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "figures"))
from b2_common import propagator, iso  # noqa: E402

p, t0, orbit = propagator()
wins = p.contact_windows(duration_s=86400, step_s=10)
p.reset(t0)
T, E, EL = [], [], {}
for k in range(0, 86400 + 1, 20):
    s = p.propagate_to(t0 + timedelta(seconds=k))
    T.append(k / 60)
    E.append(bool(s.in_eclipse))
    for n, v in (s.gs_elevations_deg or {}).items():
        EL.setdefault(n, []).append(round(v, 2))
sky = []
for w in wins:
    if w["gs_name"] != "Svalbard":
        continue
    a, b = iso(w["aos"]), iso(w["los"])
    pts, t = [], a - timedelta(seconds=30)
    while t <= b + timedelta(seconds=30):
        g = p.station_geometry_at(t, "Svalbard")
        if g and g["elevation_deg"] >= 0:
            pts.append((round(g["azimuth_deg"], 2), round(g["elevation_deg"], 2)))
        t += timedelta(seconds=10)
    sky.append(dict(aos=w["aos"], max=w["max_elevation_deg"], pts=pts))
out = dict(t0=orbit["t0_epoch"], t_min=T, eclipse=E, elev=EL, windows=wins,
           stations=[g["name"] for g in orbit["ground_stations"]], sky_svalbard=sky)
(HERE / "day_passes.json").write_text(json.dumps(out))
print(len(wins), "windows;", len(sky), "Svalbard passes")
