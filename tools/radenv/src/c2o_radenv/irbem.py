"""Optional IRBEM route (AE-8/AP-8 along an orbit, McIlwain L, SHIELDOSE-2).

IRBEM is LGPL-3.0-or-later (TOOL_MAP principle 8): it is never copied into
``tools/`` and never imported at package import. This module loads the shared
library that SpacePy ships (``pip install c2o-radenv[irbem]``) with ``ctypes``
when one of its functions is called, and raises :class:`IrbemUnavailable`
otherwise. The default install does not need it: the EOSAT-1 tables it
produces are shipped in ``data/``.

Routines used:
* ``fly_in_nasa_aeap1`` - AE-8/AP-8 at positions; IRBEM computes B/B0 and L with
  the field model each map was built on (ECSS-E-ST-10-04 Table 9-1).
* ``get_Lm`` (through SpacePy) - McIlwain L with IGRF, no external field.
* ``shieldose2`` - SHIELDOSE-2 v2.10 (Seltzer 1994, NISTIR 5477).
"""
from __future__ import annotations

import ctypes
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from .runits import YEAR_S

RE_IRBEM_KM = 6371.2
WHICHM = {("e", "MIN"): 1, ("e", "MAX"): 2, ("p", "MIN"): 3, ("p", "MAX"): 4}
SAA_DRIFT_DEG_PER_YR = 0.3          # ECSS-E-ST-10-04 9.2.1.1e NOTE, since 1960
DETECTORS = {"Al": 1, "graphite": 2, "Si": 3, "air": 4, "bone": 5, "CaF2": 6, "GaAs": 7,
             "LiF": 8, "SiO2": 9, "tissue": 10, "water": 11}


class IrbemUnavailable(RuntimeError):
    pass


_LIB = None


def lib():
    """The IRBEM shared library (a private ctypes handle, no SpacePy argtypes)."""
    global _LIB
    if _LIB is None:
        try:
            import spacepy.irbempy as ib
        except Exception as exc:  # pragma: no cover - depends on the environment
            raise IrbemUnavailable("IRBEM not available: pip install c2o-radenv[irbem] "
                                   f"(SpacePy with its IRBEM library); {exc}") from None
        _LIB = ctypes.CDLL(ib.irbemlib._name)
    return _LIB


def available() -> bool:
    try:
        lib()
        return True
    except IrbemUnavailable:
        return False


def version() -> str:
    try:
        import spacepy
        return f"IRBEM via SpacePy {spacepy.__version__}"
    except Exception:  # pragma: no cover
        return "unavailable"


# ------------------------------------------------------------------ orbit sampling
def gmst_rad(jd_ut1):
    t = (np.asarray(jd_ut1) - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t - 6.2e-6 * t ** 3)
    return np.radians((g % 86400.0) / 240.0)


def track_ecef(tle1: str, tle2: str, t0: datetime, days: float = 7.0, step_s: float = 60.0):
    """SGP4 positions rotated by GMST (pseudo-ECEF, km) and their times."""
    from sgp4.api import Satrec, jday
    sat = Satrec.twoline2rv(tle1, tle2)
    n = int(days * 86400 / step_s)
    ts = [t0 + timedelta(seconds=k * step_s) for k in range(n)]
    jd0, fr0 = jday(t0.year, t0.month, t0.day, t0.hour, t0.minute, t0.second)
    fr = fr0 + np.arange(n) * step_s / 86400.0
    jd = np.full(n, jd0)
    e, r, _ = sat.sgp4_array(jd, fr)
    if np.any(e):
        raise RuntimeError("SGP4 error along the track")
    g = gmst_rad(jd + fr)
    c, s = np.cos(g), np.sin(g)
    xyz = np.column_stack([c * r[:, 0] + s * r[:, 1], -s * r[:, 0] + c * r[:, 1], r[:, 2]])
    return xyz, ts


def decimal_year(t: datetime) -> float:
    y0 = datetime(t.year, 1, 1, tzinfo=t.tzinfo)
    y1 = datetime(t.year + 1, 1, 1, tzinfo=t.tzinfo)
    return t.year + (t - y0).total_seconds() / (y1 - y0).total_seconds()


def aep8_fly(xyz_km: np.ndarray, ts, energies, particle: str = "p", model: str = "MIN",
             shift_deg: float = 0.0, fluxtype: str = "INT") -> np.ndarray:
    """AE-8/AP-8 flux (n_E, n_t) at GEO positions (km). ``shift_deg`` rotates the
    positions eastward (SAA drift translation). Integral: cm^-2 s^-1;
    differential: cm^-2 s^-1 MeV^-1. Outside the model grid -> 0."""
    L_ = lib()
    energies = np.atleast_1d(np.asarray(energies, float))
    NT, NE = 100000, 25
    if len(energies) > NE:
        raise ValueError("at most 25 energies per call")
    whichm = WHICHM[(particle, model.upper())]
    whatf = {"DIFF": 1, "INT": 3}[fluxtype.upper()]
    a = math.radians(shift_deg)
    x = (math.cos(a) * xyz_km[:, 0] - math.sin(a) * xyz_km[:, 1]) / RE_IRBEM_KM
    y = (math.sin(a) * xyz_km[:, 0] + math.cos(a) * xyz_km[:, 1]) / RE_IRBEM_KM
    z = xyz_km[:, 2] / RE_IRBEM_KM
    E = np.zeros((NE, 2))
    E[:len(energies), 0] = energies
    out = np.zeros((len(energies), len(x)))
    I, P = ctypes.c_int, (lambda arr: arr.ctypes.data_as(ctypes.c_void_p))
    for k in range(0, len(x), NT):
        n = min(NT, len(x) - k)
        iy = np.zeros(NT, np.int32)
        idoy = np.zeros(NT, np.int32)
        ut = np.zeros(NT)
        for j in range(n):
            t = ts[k + j]
            iy[j], idoy[j] = t.year, t.timetuple().tm_yday
            ut[j] = t.hour * 3600 + t.minute * 60 + t.second
        x1, x2, x3 = np.zeros(NT), np.zeros(NT), np.zeros(NT)
        x1[:n], x2[:n], x3[:n] = x[k:k + n], y[k:k + n], z[k:k + n]
        flux = np.zeros((NE, NT))
        L_.fly_in_nasa_aeap1_(ctypes.byref(I(n)), ctypes.byref(I(1)), ctypes.byref(I(whichm)),
                              ctypes.byref(I(whatf)), ctypes.byref(I(len(energies))), P(E),
                              P(iy), P(idoy), P(ut), P(x1), P(x2), P(x3), P(flux))
        f = flux[:len(energies), :n]
        f[~np.isfinite(f) | (f < 0) | (f > 1e30)] = 0.0
        out[:, k:k + n] = f
    return out


def mcilwain_L(xyz_km: np.ndarray, ts, step: int = 5) -> np.ndarray:
    """McIlwain L along the track (IRBEM get_Lm through SpacePy, IGRF, no external
    field), every ``step`` samples, interpolated on 1/L; open field lines -> inf."""
    lib()
    import spacepy.coordinates as spc
    import spacepy.irbempy as ib
    import spacepy.time as spt
    idx = np.arange(0, len(ts), step)
    tt = spt.Ticktock([ts[i].strftime("%Y-%m-%dT%H:%M:%S") for i in idx], "ISO")
    y = spc.Coords(xyz_km[idx] / RE_IRBEM_KM, "GEO", "car", use_irbem=True)
    y.ticks = tt
    res = ib.get_Lm(tt, y, [90.0], extMag="0", intMag="IGRF")
    L = np.abs(np.asarray(res["Lm"]).ravel())
    invL = np.where(np.isfinite(L) & (L > 0) & (L < 1e30), 1.0 / L, 0.0)
    invfull = np.interp(np.arange(len(ts)), idx, invL)
    with np.errstate(divide="ignore"):
        return np.where(invfull > 0, 1.0 / invfull, np.inf)


def orbit_average(tle1: str, tle2: str, t0: datetime, energies, particle="p", model="MIN",
                  days: float = 7.0, step_s: float = 60.0, drift: bool = True) -> np.ndarray:
    """Orbit-average integral flux (cm^-2 s^-1) at ``energies`` for a TLE orbit."""
    xyz, ts = track_ecef(tle1, tle2, t0, days, step_s)
    shift = SAA_DRIFT_DEG_PER_YR * (decimal_year(t0) - 1960.0) if drift else 0.0
    return aep8_fly(xyz, ts, energies, particle, model, shift).mean(axis=1)


# ------------------------------------------------------------------ SHIELDOSE-2
def shieldose2(depths_g_cm2, solar=None, trapped_p=None, electrons=None, duration_s: float = 1.0,
               detector: str = "Si", inuc: int = 1, npts: int = 1001) -> dict:
    """Run SHIELDOSE-2 (IRBEM ``shieldose2``) on differential spectra.

    ``solar`` is a differential *fluence* (E, dPhi/dE); ``trapped_p`` and
    ``electrons`` are differential *fluxes* per second, multiplied by
    ``duration_s`` inside the code. Each is a pair of arrays or None. Returns
    rad(detector) per geometry: ``semi_infinite`` (slab, 2 pi), ``finite_slab``
    (transmission surface of a finite slab) and ``sphere`` (centre of a solid
    sphere, 4 pi: SHIELDOSE-2 prints half of it; doubled here), each with the
    components ``solar``, ``p``, ``e``, ``brem``, ``total``.
    """
    L_ = lib()
    depths = np.atleast_1d(np.asarray(depths_g_cm2, float))
    if len(depths) > 71:
        raise ValueError("SHIELDOSE-2 takes at most 71 depths")
    I, R = ctypes.c_int, ctypes.c_double
    P = lambda arr: arr.ctypes.data_as(ctypes.c_void_p)  # noqa: E731

    def grid(sp):
        if sp is None:
            return np.array([1.0, 2.0]), np.array([0.0, 0.0])
        E, f = (np.asarray(a, float) for a in sp)
        if len(E) > 301:
            Eg = np.geomspace(E[0], E[-1], 301)
            f = np.exp(np.interp(np.log(Eg), np.log(E), np.log(np.maximum(f, 1e-300))))
            E = Eg
        return E, f

    (Es, fs), (Ep, fp), (Ee, fe) = grid(solar), grid(trapped_p), grid(electrons)

    def pad(a, n):
        out = np.zeros(n)
        out[:len(a)] = a
        return out

    Z = pad(depths, 71)
    doses = [np.zeros((3, 71)) for _ in range(5)]
    L_.shieldose2_.restype = None
    L_.shieldose2_(ctypes.byref(I(DETECTORS[detector])), ctypes.byref(I(inuc)),
                   ctypes.byref(I(len(depths))), ctypes.byref(I(2)), P(Z),
                   ctypes.byref(R(Es[0])), ctypes.byref(R(Es[-1])),
                   ctypes.byref(R(Ep[0])), ctypes.byref(R(Ep[-1])), ctypes.byref(I(npts)),
                   ctypes.byref(R(Ee[0])), ctypes.byref(R(Ee[-1])), ctypes.byref(I(npts)),
                   ctypes.byref(I(len(Es))), ctypes.byref(I(len(Ep))), ctypes.byref(I(len(Ee))),
                   ctypes.byref(R(1.0)), ctypes.byref(R(duration_s)),
                   P(pad(Es, 301)), P(pad(fs, 301)), P(pad(Ep, 301)), P(pad(fp, 301)),
                   P(pad(Ee, 301)), P(pad(fe, 301)), *[P(d) for d in doses])
    n = len(depths)
    out = {}
    for gi, geom in enumerate(("semi_infinite", "finite_slab", "sphere")):
        k = 2.0 if geom == "sphere" else 1.0
        out[geom] = {name: (k * d[gi, :n]).tolist()
                     for name, d in zip(("solar", "p", "e", "brem", "total"), doses)}
    out["depth_g_cm2"] = depths.tolist()
    return out


# ------------------------------------------------------------------ shipped-table generators
def _eosat1_orbit():
    from c2o_core import eosat1
    o = eosat1.load().orbit
    return o.tle1, o.tle2, o.epoch


def eosat1_trapped_table(path: Path) -> None:
    """Write ``eosat1_ap8.csv`` or ``eosat1_ae8.csv`` (chosen by the file name)."""
    from .spectra import EE, EP
    tle1, tle2, t0 = _eosat1_orbit()
    xyz, ts = track_ecef(tle1, tle2, t0, 7.0, 60.0)
    shift = SAA_DRIFT_DEG_PER_YR * (2026.64 - 1960.0)   # D3 Ch. 3/6: TLE epoch as 2026.64
    part = "p" if "ap8" in Path(path).name else "e"
    E = EP if part == "p" else EE
    cols = [aep8_fly(xyz, ts, E, part, m, shift).mean(axis=1) for m in ("MIN", "MAX")]
    name = "AP8" if part == "p" else "AE8"
    lines = [f"# EOSAT-1 TLE (sim/configs/eosat1/orbit.yaml) orbit-average integral flux >E, cm^-2 s^-1\n",
             f"# SGP4 7 d at 60 s from {t0.isoformat()}; IRBEM fly_in_nasa_aeap1; longitude shift "
             f"{shift:.3f} deg east ({version()})\n",
             f"# E_MeV,{name}MIN,{name}MAX\n"]
    lines += [f"{e:g},{a:.10g},{b:.10g}\n" for e, a, b in zip(E, *cols)]
    Path(path).write_text("".join(lines), encoding="utf-8", newline="\n")


def eosat1_lshell_table(path: Path) -> None:
    """McIlwain L at every 60 s sample of the 7-day EOSAT-1 track (open lines as 999)."""
    tle1, tle2, t0 = _eosat1_orbit()
    xyz, ts = track_ecef(tle1, tle2, t0, 7.0, 60.0)
    L = mcilwain_L(xyz, ts)
    lines = ["# EOSAT-1 TLE, McIlwain L (IRBEM get_Lm, IGRF, no external field), 7 d at 60 s, "
             "every 5th sample computed and interpolated on 1/L; 999 = open field line\n",
             f"# {version()}\n# L\n"]
    lines += [f"{(x if np.isfinite(x) else 999.0):.8g}\n" for x in L]
    Path(path).write_text("".join(lines), encoding="utf-8", newline="\n")


def eosat1_shieldose2_table(path: Path) -> None:
    """SHIELDOSE-2 solid-sphere and slab dose for the EOSAT-1 baseline environment
    (AP-8 MIN, AE-8 MAX, ESP 95 % transmitted; 3-yr design life and 2-yr phase)."""
    from .dose import DEPTHS_MM, environment
    from .runits import g_cm2_al
    rows = ["# SHIELDOSE-2 v2.10 (IRBEM) dose in Si, rad, INUC=1 (no nuclear attenuation)\n",
            f"# environment: AP-8 MIN + AE-8 MAX orbit averages, ESP transmitted; {version()}\n",
            "# case_years,cl,depth_mm_al,geometry(0=semi_inf 1=finite_slab 2=sphere),solar,p,e,brem,total\n"]
    for years, cl in ((3.0, 0.95), (2.0, 0.95), (3.0, 0.90)):
        env = environment(years=years, confidence=cl)
        sol = env["s"].differential()
        tp = env["p_flux"].differential()
        te = env["e_flux"].differential()
        r = shieldose2([g_cm2_al(m) for m in DEPTHS_MM], solar=sol[:2], trapped_p=tp[:2],
                       electrons=te[:2], duration_s=years * YEAR_S)
        for gi, geom in enumerate(("semi_infinite", "finite_slab", "sphere")):
            for j, mm in enumerate(DEPTHS_MM):
                g = r[geom]
                rows.append(f"{years:g},{cl:g},{mm:g},{gi},{g['solar'][j]:.6g},{g['p'][j]:.6g},"
                            f"{g['e'][j]:.6g},{g['brem'][j]:.6g},{g['total'][j]:.6g}\n")
    Path(path).write_text("".join(rows), encoding="utf-8", newline="\n")
