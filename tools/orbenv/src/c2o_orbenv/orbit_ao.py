"""Density, AO flux and fluence along an orbit track.

The atmosphere along the track comes from one of three sources:

``table``  the shipped global-mean table at each point's geodetic height (no
           latitude, local-time or season dependence; quick, no extra needed);
``pymsis`` NRLMSIS 2.1 at each point (optional extra), the method of books/D3
           ``analysis/ch10_ao_fluence.py``;
``file``   a CSV of NRLMSIS output on the same track, made by the user with any
           NRLMSIS program (TOOL_MAP principle 8: the tool reads the user's output
           file). ``examples/eosat1/eosat1_msis_track.csv`` is one, for EOSAT-1.

Faces are body-fixed normals in the nominal frame (+X along track, +Y orbit
normal, +Z zenith). Sun-tracking wings rotate about +Y and face the projection
of the Sun direction on the X-Z plane (SADA about Y, as D3 Chapter 10); the
wing ``front`` faces the Sun and ``back`` is its opposite side.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from . import ao
from .atmosphere import table
from .track import Track, body_axes

#: the D3 face set; names as in books/D3 Chapter 10
DEFAULT_FACES = {"+X (ram)": (1, 0, 0), "-X (wake)": (-1, 0, 0), "+Y": (0, 1, 0),
                 "-Y (sun side)": (0, -1, 0), "+Z (zenith)": (0, 0, 1), "-Z (nadir)": (0, 0, -1)}


@dataclass
class TrackAtmosphere:
    rho: np.ndarray
    n_o: np.ndarray
    T: np.ndarray
    f107: float
    source: str

    def mean(self) -> dict:
        return {"rho": float(self.rho.mean()), "n_O": float(self.n_o.mean()),
                "T": float(self.T.mean())}


def atmosphere_table(trk: Track, f107: float) -> TrackAtmosphere:
    t = table()
    return TrackAtmosphere(np.asarray(t.rho(trk.h_m, f107)),
                           np.asarray(t.number_density("O", trk.h_m, f107)),
                           np.asarray(t.temperature(trk.h_m, f107)), f107,
                           "NRLMSIS 2.1 global-mean table at the track height")


def atmosphere_pymsis(trk: Track, f107: float, ap: float = 15.0,
                      shift: timedelta = timedelta(0)) -> TrackAtmosphere:
    from . import msis
    dates = trk.dates64 + np.timedelta64(int(round(shift.total_seconds())), "s")
    m = msis.point(dates, trk.lon_deg, trk.lat_deg, trk.h_m / 1e3, f107, ap)
    return TrackAtmosphere(np.asarray(m["rho"]), np.asarray(m["O"]), np.asarray(m["T"]), f107,
                           f"NRLMSIS 2.1 (pymsis {msis.version()}) on the track, Ap {ap:g}")


def read_track_file(path: str | Path) -> dict:
    """Read a CSV with columns t_s, h_km and F<f>_rho, F<f>_O, F<f>_T (SI)."""
    path = Path(path)
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
    head = lines[0].split(",")
    arr = np.loadtxt(lines[1:], delimiter=",", ndmin=2)
    cols = {h: arr[:, i] for i, h in enumerate(head)}
    fs = sorted({float(h[1:].split("_")[0]) for h in head if h.startswith("F")})
    return {"cols": cols, "f107": fs, "path": str(path)}


def atmosphere_file(trk: Track, f107: float, path: str | Path, tol_h_m: float = 50.0) -> TrackAtmosphere:
    d = read_track_file(path)
    cols = d["cols"]
    key = f"F{f107:g}"
    if f"{key}_O" not in cols:
        raise KeyError(f"{path}: no columns for F10.7 = {f107:g} (has {d['f107']})")
    if len(cols["t_s"]) != len(trk):
        raise ValueError(f"{path}: {len(cols['t_s'])} rows, the track has {len(trk)} points")
    dt = np.diff(cols["t_s"])
    if len(dt) and not np.allclose(dt, trk.step_s):
        raise ValueError(f"{path}: time step differs from the track's {trk.step_s} s")
    dh = np.abs(cols["h_km"] * 1e3 - trk.h_m).max()
    if dh > tol_h_m:
        raise ValueError(f"{path}: heights differ from the track by up to {dh:.0f} m; "
                         "the file was made for another orbit or start time")
    return TrackAtmosphere(cols[f"{key}_rho"], cols[f"{key}_O"], cols[f"{key}_T"], f107,
                           f"NRLMSIS output file {Path(path).name}")


def track_atmosphere(trk: Track, f107: float, source: str = "table", file=None, ap: float = 15.0,
                     shift: timedelta = timedelta(0)) -> TrackAtmosphere:
    if source == "table":
        return atmosphere_table(trk, f107)
    if source == "pymsis":
        return atmosphere_pymsis(trk, f107, ap, shift)
    if source == "file":
        if file is None:
            raise ValueError("density source 'file' needs a file path")
        return atmosphere_file(trk, f107, file)
    raise ValueError("density source must be table, pymsis or file")


def sun_track_normals(trk: Track) -> np.ndarray:
    """Inertial unit normal of a Sun-tracking wing (rotation about body +Y)."""
    from c2o_core.orbit import sun_vector_eci
    out = np.empty((len(trk), 3))
    for i in range(len(trk)):
        x, _y, z = body_axes(trk.r_m[i], trk.v_m_s[i])
        s = sun_vector_eci(trk.t[i])
        sp = np.array([np.dot(s, x), np.dot(s, z)])
        nrm = np.linalg.norm(sp)
        sp = np.array([1.0, 0.0]) if nrm < 1e-9 else sp / nrm
        out[i] = sp[0] * x + sp[1] * z
    return out


def face_cosines(trk: Track, faces: dict | None = None, wings: bool = True) -> dict[str, np.ndarray]:
    """cos(normal, incoming-air direction) per face along the track."""
    faces = DEFAULT_FACES if faces is None else faces
    u = trk.vrel_m_s / trk.vrel_mag[:, None]
    out = {}
    axes = [body_axes(trk.r_m[i], trk.v_m_s[i]) for i in range(len(trk))]
    for name, nb in faces.items():
        nb = np.asarray(nb, float)
        nb = nb / np.linalg.norm(nb)
        out[name] = np.array([float(np.dot(nb[0] * x + nb[1] * y + nb[2] * z, u[i]))
                              for i, (x, y, z) in enumerate(axes)])
    if wings:
        nw = sun_track_normals(trk)
        c = np.einsum("ij,ij->i", nw, u)
        out["wing front"] = c
        out["wing back"] = -c
    return out


def face_fluxes(trk: Track, atm: TrackAtmosphere, cosines: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Drifting-Maxwellian flux (m^-2 s^-1) per face along the track."""
    V = trk.vrel_mag
    out = {k: ao.flux(atm.n_o, V, atm.T, c) for k, c in cosines.items()}
    out["tumbling"] = np.array([ao.tumbling_flux(n, v, T) for n, v, T in zip(atm.n_o, V, atm.T)])
    out["cold beam ram"] = atm.n_o * V
    return out


def monthly_forecast_fluence(trk: Track, months: list[tuple[str, float]], duration_s: float,
                             source: str = "table", ap: float = 15.0, stride: int = 4,
                             normal=(1, 0, 0)) -> dict:
    """Ram fluence summed month by month along an F10.7 series (D3 Chapter 10 method).

    Each month k uses F10.7 of that month; with ``pymsis`` the track dates are
    shifted by k x 30.4375 d so season and local time follow the calendar; with
    ``table`` only F10.7 changes. Every ``stride``-th track point is used.
    Each month contributes mean flux x duration / len(months).
    """
    cos = face_cosines(trk, {"n": normal}, wings=False)["n"][::stride]
    V = trk.vrel_mag[::stride]
    sub = Track([trk.t[i] for i in range(0, len(trk), stride)], trk.lat_deg[::stride],
                trk.lon_deg[::stride], trk.h_m[::stride], trk.r_m[::stride], trk.v_m_s[::stride],
                trk.vrel_m_s[::stride], trk.step_s * stride)
    cum = 0.0
    curve = []
    for k, (tag, f) in enumerate(months):
        shift = timedelta(seconds=round(k * 30.4375 * 86400))
        atm = track_atmosphere(sub, f, source, ap=ap, shift=shift)
        g = float(np.mean(ao.flux(atm.n_o, V, atm.T, cos)))
        cum += g * duration_s / len(months)
        curve.append({"month": tag, "f107": f, "ram_flux_m2_s": g, "fluence_m2": cum})
    return {"fluence_m2": cum, "mean_f107": float(np.mean([f for _, f in months])), "curve": curve}


def start_of(trk: Track) -> datetime:
    return trk.t[0]
