"""Shared helpers for D3 chapters 1-4 (activity data, orbit track, IGRF, IRBEM).

Used by analysis/ch01_*.py ... ch04_*.py and figures/scripts/fig_d3_01..04_*.py.
Stdlib + numpy + sgp4 + pyyaml; IGRF-14 through ppigrf (bundled IGRF14.shc);
McIlwain L and AE-8/AP-8 through the IRBEM library as shipped with SpacePy 0.7
(spacepy.irbempy). Data files are cached once in analysis/data/ (see DATA below).
"""
from __future__ import annotations

import ctypes
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
DATA = HERE / "data"

MU = 398600.4418            # km^3/s^2 (WGS-84)
RE = 6378.137               # km, WGS-84 equatorial radius
F_WGS84 = 1.0 / 298.257223563
RE_IGRF = 6371.2            # km, IGRF reference radius
C_LIGHT = 299792458.0       # m/s
M_P_MEV = 938.272           # proton rest energy, MeV
YEAR_S = 365.25 * 86400.0


# ------------------------------------------------------------------ config
def load_orbit():
    o = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
    return o


def tle():
    o = load_orbit()
    return o["tle_line1"], o["tle_line2"], o["t0_epoch"]


# ------------------------------------------------------------------ time / frames
def gmst_rad(jd_ut1):
    t = (np.asarray(jd_ut1) - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * t
         + 0.093104 * t * t - 6.2e-6 * t ** 3)
    return np.radians((g % 86400.0) / 240.0)


def ecef_to_geodetic(x, y, z):
    """WGS-84 geodetic lat, lon [deg], h [km]; vectorised."""
    x, y, z = map(np.asarray, (x, y, z))
    e2 = F_WGS84 * (2 - F_WGS84)
    lon = np.arctan2(y, x)
    p = np.hypot(x, y)
    lat = np.arctan2(z, p * (1 - e2))
    for _ in range(8):
        N = RE / np.sqrt(1 - e2 * np.sin(lat) ** 2)
        h = p / np.cos(lat) - N
        lat = np.arctan2(z, p * (1 - e2 * N / (N + h)))
    N = RE / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    h = p / np.cos(lat) - N
    return np.degrees(lat), np.degrees(lon), h


def geodetic_to_ecef(lat, lon, h):
    e2 = F_WGS84 * (2 - F_WGS84)
    lat, lon = np.radians(lat), np.radians(lon)
    N = RE / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    x = (N + h) * np.cos(lat) * np.cos(lon)
    y = (N + h) * np.cos(lat) * np.sin(lon)
    z = (N * (1 - e2) + h) * np.sin(lat)
    return x, y, z


def track(hours=24.0, step_s=30.0, tle_lines=None, t0=None):
    """SGP4 track of the EOSAT-1 TLE (or given lines). Returns dict of arrays.

    Keys: t (datetime list), jd, lat, lon (deg, WGS-84 geodetic), h (km),
    r_ecef (N,3 km), rmag (km).
    """
    from sgp4.api import Satrec, jday
    l1, l2, ep = tle() if tle_lines is None else tle_lines
    sat = Satrec.twoline2rv(l1, l2)
    t0 = datetime.fromisoformat((t0 or ep).replace("Z", "+00:00"))
    n = int(round(hours * 3600 / step_s))
    ts = [t0 + timedelta(seconds=k * step_s) for k in range(n)]
    jd0, fr0 = jday(t0.year, t0.month, t0.day, t0.hour, t0.minute, t0.second)
    fr = fr0 + np.arange(n) * step_s / 86400.0
    jd = np.full(n, jd0)
    e, r, v = sat.sgp4_array(jd, fr)
    if np.any(e):
        raise RuntimeError("SGP4 error")
    g = gmst_rad(jd + fr)
    c, s = np.cos(g), np.sin(g)
    x = c * r[:, 0] + s * r[:, 1]
    y = -s * r[:, 0] + c * r[:, 1]
    z = r[:, 2]
    lat, lon, h = ecef_to_geodetic(x, y, z)
    return {"t": ts, "jd": jd + fr, "lat": lat, "lon": lon, "h": h,
            "r_ecef": np.column_stack([x, y, z]), "rmag": np.linalg.norm(r, axis=1)}


def circular_track(alt_km, inc_deg, days=7.0, step_s=60.0, raan0_deg=0.0,
                   t0="2026-08-20T12:00:00Z"):
    """Idealised circular orbit (Kepler + Earth rotation), for altitude and
    inclination sweeps where only the sampled positions matter. Spherical
    Earth radius RE for the orbit radius; geodetic altitude computed after."""
    a = RE + alt_km
    n = math.sqrt(MU / a ** 3)
    N = int(round(days * 86400 / step_s))
    tt = np.arange(N) * step_s
    u = n * tt
    i = math.radians(inc_deg)
    raan = math.radians(raan0_deg)
    xi = a * (np.cos(raan) * np.cos(u) - np.sin(raan) * np.sin(u) * np.cos(i))
    yi = a * (np.sin(raan) * np.cos(u) + np.cos(raan) * np.sin(u) * np.cos(i))
    zi = a * np.sin(u) * np.sin(i)
    th = 7.2921150e-5 * tt
    x = np.cos(th) * xi + np.sin(th) * yi
    y = -np.sin(th) * xi + np.cos(th) * yi
    lat, lon, h = ecef_to_geodetic(x, y, zi)
    t0d = datetime.fromisoformat(t0.replace("Z", "+00:00"))
    return {"t": [t0d + timedelta(seconds=float(s)) for s in tt], "lat": lat,
            "lon": lon, "h": h, "r_ecef": np.column_stack([x, y, zi])}


def decimal_year(dt: datetime) -> float:
    y0 = datetime(dt.year, 1, 1, tzinfo=dt.tzinfo)
    y1 = datetime(dt.year + 1, 1, 1, tzinfo=dt.tzinfo)
    return dt.year + (dt - y0).total_seconds() / (y1 - y0).total_seconds()


# ------------------------------------------------------------------ IGRF-14
def igrf_B(lat, lon, h_km, date: datetime):
    """IGRF-14 |B| and components (nT) at geodetic lat/lon/h via ppigrf."""
    import ppigrf
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        Be, Bn, Bu = ppigrf.igrf(np.asarray(lon), np.asarray(lat), np.asarray(h_km),
                                 date.replace(tzinfo=None))
    Be, Bn, Bu = (np.squeeze(np.asarray(b)) for b in (Be, Bn, Bu))
    return np.sqrt(Be ** 2 + Bn ** 2 + Bu ** 2), Be, Bn, Bu


def igrf_dipole_coeffs(date: datetime):
    """g10, g11, h11 (nT) of IGRF-14 at date, interpolated from ppigrf's file."""
    import ppigrf
    g, h = ppigrf.get_igrf_coeffs(date.replace(tzinfo=None)) if hasattr(
        ppigrf, "get_igrf_coeffs") else (None, None)
    if g is not None:
        return float(g[1][0]), float(g[1][1]), float(h[1][1])
    return _dipole_from_shc(date)


def _dipole_from_shc(date: datetime):
    import ppigrf
    shc = Path(ppigrf.__file__).with_name("IGRF14.shc")
    lines = [ln for ln in shc.read_text().splitlines() if not ln.startswith("#")]
    years = np.array([float(x) for x in lines[1].split()])
    rows = {}
    for ln in lines[2:]:
        p = ln.split()
        n, m = int(p[0]), int(p[1])
        rows[(n, m)] = np.array([float(x) for x in p[2:]])
    yr = decimal_year(date if date.tzinfo else date.replace(tzinfo=timezone.utc))
    def val(n, m):
        return float(np.interp(yr, years, rows[(n, m)]))
    return val(1, 0), val(1, 1), val(1, -1)


def dipole_params(date: datetime):
    """Centred-dipole B0 (T), dipole moment (A m^2), north geomagnetic pole
    (lat, lon deg) from IGRF-14 degree-1 terms."""
    g10, g11, h11 = _dipole_from_shc(date)
    B0 = math.sqrt(g10 ** 2 + g11 ** 2 + h11 ** 2) * 1e-9
    M = 4 * math.pi * (RE_IGRF * 1e3) ** 3 * B0 / (4e-7 * math.pi)
    # north geomagnetic pole (where the dipole axis pierces in the north)
    colat = math.degrees(math.acos(-g10 * 1e-9 / B0))
    lon = math.degrees(math.atan2(-h11, -g11))
    return {"g10": g10, "g11": g11, "h11": h11, "B0_T": B0, "M_Am2": M,
            "pole_lat": 90 - colat, "pole_lon": lon}


# ------------------------------------------------------------------ IRBEM
_LIB = None


def _irbem():
    global _LIB
    if _LIB is None:
        import spacepy.irbempy as ib
        _LIB = ib.irbemlib if hasattr(ib, "irbemlib") else ib._load_lib()
    return _LIB


def irbem_Lm_B(times, lat, lon, h_km, signed=False):
    """McIlwain Lm (IGRF internal field, no external field), local B and
    equatorial Bmin (nT) for geodetic positions; uses spacepy.irbempy.get_Lm.
    IRBEM returns a negative Lm where the drift shell through the point does not
    close around the Earth; by default |Lm| is returned (signed=True keeps the sign).
    Bad values (>1e30) are returned as NaN."""
    import spacepy.time as spt
    import spacepy.coordinates as spc
    import spacepy.irbempy as ib
    lat, lon, h_km = map(np.atleast_1d, (lat, lon, h_km))
    out_L, out_B, out_Bmin = [], [], []
    CH = 20000
    for k in range(0, len(lat), CH):
        sl = slice(k, k + CH)
        tt = spt.Ticktock([t.replace(tzinfo=None) for t in times[sl]], "UTC")
        y = spc.Coords(np.column_stack([h_km[sl], lat[sl], lon[sl]]), "GDZ", "sph",
                       use_irbem=True)
        d = ib.get_Lm(tt, y, [90], extMag="0", intMag="IGRF")
        L = np.asarray(d["Lm"]).reshape(-1).astype(float)
        L[np.abs(L) > 1e30] = np.nan
        if not signed:
            L = np.abs(L)
        out_L.append(L)
        out_B.append(np.asarray(d["Blocal"], float))
        out_Bmin.append(np.asarray(d["Bmin"], float))
    return np.concatenate(out_L), np.concatenate(out_B), np.concatenate(out_Bmin)


def aep8_flux(bbo, L, energies, model="MIN", particles="p", fluxtype="INT"):
    """AE-8/AP-8 flux via IRBEM get_ae8_ap8_flux for arrays of B/B0 and L.

    energies in MeV; returns array (N, nE) in cm^-2 s^-1 (INT) or
    cm^-2 s^-1 MeV^-1 (DIFF). NaN/negative -> 0 (outside model grid)."""
    lib = _irbem()
    whichm = {("e", "MIN"): 1, ("e", "MAX"): 2, ("p", "MIN"): 3, ("p", "MAX"): 4}[
        (particles, model.upper())]
    whatf = {"DIFF": 1, "INT": 3}[fluxtype.upper()]
    energies = np.atleast_1d(np.asarray(energies, float))
    NT, NE = 100000, 25
    assert len(energies) <= NE
    bbo = np.asarray(bbo, float)
    L = np.asarray(L, float)
    out = np.zeros((len(bbo), len(energies)))
    real8, int4 = ctypes.c_double, ctypes.c_int
    E = np.zeros((NE, 2))          # Fortran E(2, NE)
    E[:len(energies), 0] = energies
    for k in range(0, len(bbo), NT):
        n = min(NT, len(bbo) - k)
        B_arr = np.zeros(NT)
        L_arr = np.zeros(NT)
        b = bbo[k:k + n].copy()
        l_ = L[k:k + n].copy()
        bad = ~np.isfinite(b) | ~np.isfinite(l_)
        b[bad] = 1.0
        l_[bad] = 20.0
        B_arr[:n] = b
        L_arr[:n] = l_
        flux = np.zeros((NE, NT))   # Fortran flux(NT, NE)
        lib.get_ae8_ap8_flux(
            int4(n), int4(whichm), int4(whatf), int4(len(energies)),
            E.ctypes.data_as(ctypes.POINTER((real8 * 2) * NE)),
            B_arr.ctypes.data_as(ctypes.POINTER(real8 * NT)),
            L_arr.ctypes.data_as(ctypes.POINTER(real8 * NT)),
            flux.ctypes.data_as(ctypes.POINTER((real8 * NT) * NE)))
        f = flux[:len(energies), :n].T
        f[~np.isfinite(f) | (f < 0)] = 0.0
        f[bad, :] = 0.0
        out[k:k + n] = f
    return out


# ------------------------------------------------------------------ activity data
def load_gfz():
    """Daily GFZ Kp/ap/Ap/SN/F10.7 file. Returns dict of arrays."""
    p = DATA / "gfz_Kp_ap_Ap_SN_F107_since_1932.txt"
    rows = [ln.split() for ln in p.read_text().splitlines() if not ln.startswith("#")]
    a = np.array([[float(x) for x in r] for r in rows])
    dates = [datetime(int(r[0]), int(r[1]), int(r[2]), tzinfo=timezone.utc) for r in a]
    return {"date": dates, "year": a[:, 0].astype(int), "month": a[:, 1].astype(int),
            "day": a[:, 2].astype(int), "kp": a[:, 7:15], "ap": a[:, 15:23],
            "Ap": a[:, 23], "SN": a[:, 24], "F107obs": a[:, 25], "F107adj": a[:, 26],
            "D": a[:, 27]}


def load_swpc_pred():
    return json.loads((DATA / "swpc_predicted_solar_cycle.json").read_text())


def load_swpc_obs():
    return json.loads((DATA / "swpc_observed_solar_cycle_indices.json").read_text())


def load_nist(name):
    """Parse a cached NIST STAR html table (e.g. 'pstar_014'). Returns array
    columns: T [MeV], Se, Sn, St [MeV cm2/g], Rcsda, Rproj [g/cm2] (ESTAR differs)."""
    import re
    t = (DATA / "nist" / f"{name}.html").read_text(errors="ignore")
    t = re.sub(r"<[^>]*>", " ", t)
    i = t.find("DETOUR") if "DETOUR" in t else t.find("Factor")
    nums = re.findall(r"[0-9]\.[0-9]{3}E[+-][0-9]{2}|[0-9]\.[0-9]{4}", t[i:])
    vals = [float(x) for x in nums]
    ncol = 7
    k = len(vals) // ncol * ncol
    return np.array(vals[:k]).reshape(-1, ncol)


def write_json(obj, path: Path):
    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, datetime):
            return o.isoformat()
        raise TypeError(type(o))
    path.write_text(json.dumps(obj, indent=1, default=conv), encoding="utf-8")


def aep8_fly(times, lat, lon, h_km, energies, model="MIN", particles="p",
             fluxtype="INT"):
    """AE-8/AP-8 via IRBEM fly_in_nasa_aeap1 at geodetic positions (sysaxes 0,
    GDZ: alt km, lat, lon). IRBEM evaluates B/B0 and L with the field model the
    AE-8/AP-8 maps were built on, so the result does not depend on the date
    (checked in ch03_trapped_spectra.py). Units as aep8_flux."""
    lib = _irbem()
    whichm = {("e", "MIN"): 1, ("e", "MAX"): 2, ("p", "MIN"): 3, ("p", "MAX"): 4}[
        (particles, model.upper())]
    whatf = {"DIFF": 1, "INT": 3}[fluxtype.upper()]
    energies = np.atleast_1d(np.asarray(energies, float))
    NT, NE = 100000, 25
    real8, int4 = ctypes.c_double, ctypes.c_int
    E = np.zeros((NE, 2))
    E[:len(energies), 0] = energies
    lat, lon, h_km = map(lambda a: np.atleast_1d(np.asarray(a, float)), (lat, lon, h_km))
    out = np.zeros((len(lat), len(energies)))
    for k in range(0, len(lat), NT):
        n = min(NT, len(lat) - k)
        iy = np.zeros(NT, np.int32); idoy = np.zeros(NT, np.int32); ut = np.zeros(NT)
        x1 = np.zeros(NT); x2 = np.zeros(NT); x3 = np.zeros(NT)
        for j in range(n):
            t = times[k + j]
            iy[j] = t.year
            idoy[j] = t.timetuple().tm_yday
            ut[j] = t.hour * 3600 + t.minute * 60 + t.second
        x1[:n] = h_km[k:k + n]; x2[:n] = lat[k:k + n]; x3[:n] = lon[k:k + n]
        flux = np.zeros((NE, NT))
        lib.fly_in_nasa_aeap1(
            int4(n), int4(0), int4(whichm), int4(whatf), int4(len(energies)),
            E.ctypes.data_as(ctypes.POINTER((real8 * 2) * NE)),
            iy.ctypes.data_as(ctypes.POINTER(int4 * NT)),
            idoy.ctypes.data_as(ctypes.POINTER(int4 * NT)),
            ut.ctypes.data_as(ctypes.POINTER(real8 * NT)),
            x1.ctypes.data_as(ctypes.POINTER(real8 * NT)),
            x2.ctypes.data_as(ctypes.POINTER(real8 * NT)),
            x3.ctypes.data_as(ctypes.POINTER(real8 * NT)),
            flux.ctypes.data_as(ctypes.POINTER((real8 * NT) * NE)))
        f = flux[:len(energies), :n].T
        f[~np.isfinite(f) | (f < 0) | (f > 1e30)] = 0.0
        out[k:k + n] = f
    return out
