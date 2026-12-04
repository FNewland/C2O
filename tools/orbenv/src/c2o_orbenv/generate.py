"""Developer commands that (re)make the shipped derived tables. Never called by a tool run.

``c2o-orbenv data refresh <name>`` runs one of these; the new SHA-256 must then be
written into ``data/MANIFEST.yaml`` by hand (the manifest is not edited by code).

* ``nrlmsis21_global_mean_ap15``: NRLMSIS 2.1 global means (pymsis needed).
* ``f107_monthly_obs``: monthly means of observed F10.7 from the GFZ Kp/ap/F10.7
  file that books/D3 cached (CC BY 4.0), given as a path.
* EOSAT-1 track sample (examples/eosat1/eosat1_msis_track.csv): NRLMSIS 2.1 on the
  24 h SGP4 track of the EOSAT-1 TLE, F10.7 = 70, 140, 200, Ap 15.
"""
from __future__ import annotations


from pathlib import Path

import numpy as np

from . import msis

#: altitude grid (km) and F10.7 grid (sfu) of books/D3 analysis/ch14_lifetime.py
ALTS_KM = np.arange(100.0, 811.0, 10.0)
F107_GRID = (65, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 180, 200, 230, 260)
GM_COLUMNS = ("alt_km", "f107", "rho", "O", "N2", "O2", "He", "H", "N", "T")
TRACK_F107 = (70, 140, 200)


def global_mean_table(path: Path, ap: float = 15.0) -> None:
    lines = [f"# NRLMSIS 2.1 (pymsis {msis.version()}) cos-latitude-weighted global mean, "
             f"lat -87.5..87.5 step 5, lon 0..345 step 15, dates {', '.join(msis.GLOBAL_MEAN_DATES)}, "
             f"Ap {ap:g}, F10.7 = 81-day mean; SI units (kg/m3, m-3, K)\n",
             ",".join(GM_COLUMNS) + "\n"]
    for f in F107_GRID:
        d = msis.global_mean_profile(ALTS_KM, float(f), ap)
        for i, h in enumerate(ALTS_KM):
            vals = [d[k][i] for k in ("rho", "O", "N2", "O2", "He", "H", "N", "T")]
            lines.append(f"{h:.1f},{f:d}," + ",".join(f"{v:.10e}" for v in vals) + "\n")
    Path(path).write_text("".join(lines), encoding="utf-8", newline="\n")


def f107_monthly_obs(gfz_path: Path, path: Path) -> None:
    acc: dict[tuple[int, int], list[float]] = {}
    for ln in Path(gfz_path).read_text(encoding="utf-8").splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        q = ln.split()
        f = float(q[25])
        if f > 0:
            acc.setdefault((int(q[0]), int(q[1])), []).append(f)
    lines = ["# Monthly mean of daily observed F10.7 (sfu), days with a value only; from the GFZ "
             "Kp/ap/Ap/SN/F10.7 file (Matzka et al. 2021, CC BY 4.0) as cached by books/D3 "
             "analysis/data on 2026-12-01\n", "year,month,f107obs_mean,n_days\n"]
    for (y, m), v in sorted(acc.items()):
        lines.append(f"{y},{m},{repr(float(np.mean(v)))},{len(v)}\n")
    Path(path).write_text("".join(lines), encoding="utf-8", newline="\n")


def eosat1_track_file(path: Path, cfg=None, ap: float = 15.0) -> None:
    from .track import eosat1_track
    trk = eosat1_track(cfg)
    dates = trk.dates64
    cols = ["t_s", "h_km"]
    data = [np.arange(len(trk)) * trk.step_s, trk.h_m / 1e3]
    for f in TRACK_F107:
        m = msis.point(dates, trk.lon_deg, trk.lat_deg, trk.h_m / 1e3, float(f), ap)
        for k in ("rho", "O", "T"):
            cols.append(f"F{f}_{k}")
            data.append(m[k])
    head = (f"# NRLMSIS 2.1 (pymsis {msis.version()}) on the SGP4 track of the EOSAT-1 TLE "
            f"(sim/configs/eosat1/orbit.yaml), {trk.source['start']}, 24 h, 30 s, Ap {ap:g}, "
            "F10.7 daily = 81-day mean; rho kg/m3, O m-3, T K. Made by "
            "c2o_orbenv.generate.eosat1_track_file\n")
    arr = np.column_stack(data)
    body = "\n".join(",".join(f"{x:.6e}" if j >= 2 else f"{x:.6f}" for j, x in enumerate(row))
                     for row in arr)
    Path(path).write_text(head + ",".join(cols) + "\n" + body + "\n", encoding="utf-8",
                          newline="\n")

