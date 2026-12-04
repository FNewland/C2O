#!/usr/bin/env python3
"""Shared orbit, Sun and geometry helpers for D3 chapters 9-12.

Re-uses the baseline functions of 00_baseline_check.py (TLE reading, SGP4 track
with a true WGS-84 geodetic conversion) and adds:

  * a low-precision solar ephemeris (Astronomical Almanac / Meeus form,
    accuracy about 0.01 deg, ample for shadow and beta-angle work);
  * a conical umbra/penumbra shadow test (same geometry as the simulator's
    smo_common.orbit.eclipse, written independently here);
  * the local orbital frame of the nominal nadir attitude
    (geometry.yaml: +X ~ velocity, +Y = orbit normal side, +Z = zenith);
  * an IRBEM wrapper that evaluates AE-8/AP-8 along a whole track in one call
    (spacepy's get_AEP8 handles one point only).

Nothing here writes files. Imported by ch09_*.py ... ch12_*.py.
"""
from __future__ import annotations

import ctypes
import importlib.util
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("baseline", HERE / "00_baseline_check.py")
baseline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(baseline)

MU = baseline.MU            # km^3/s^2
RE = baseline.RE            # km (WGS-84 equatorial)
OMEGA_E = baseline.OMEGA_E  # rad/s
YEAR_S = baseline.YEAR_S
AU_KM = 149597870.7
R_SUN_KM = 696000.0
CFG = baseline.CFG


def inputs() -> dict:
    return baseline.read_inputs()


def track(hours: float = 24.0, step_s: float = 30.0, start: datetime | None = None):
    """SGP4 track: list of (t, lat, lon, h_wgs84, r_eci, v_eci, |v_rel|, gmst)."""
    inp = inputs()
    if start is not None:
        inp = dict(inp)
        inp["t0"] = start.strftime("%Y-%m-%dT%H:%M:%SZ")
    return baseline.track(inp, hours=hours, step_s=step_s)


def jd_of(t: datetime) -> float:
    t = t.astimezone(timezone.utc) if t.tzinfo else t.replace(tzinfo=timezone.utc)
    j2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    return 2451545.0 + (t - j2000).total_seconds() / 86400.0


def sun_eci(t: datetime):
    """Unit vector to the Sun (true-of-date ~ ECI) and distance [km]."""
    n = jd_of(t) - 2451545.0
    L = math.radians((280.460 + 0.9856474 * n) % 360.0)
    g = math.radians((357.528 + 0.9856003 * n) % 360.0)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    eps = math.radians(23.439 - 4.0e-7 * n)
    r_au = 1.00014 - 0.01671 * math.cos(g) - 0.00014 * math.cos(2 * g)
    u = np.array([math.cos(lam), math.cos(eps) * math.sin(lam), math.sin(eps) * math.sin(lam)])
    return u, r_au * AU_KM


def shadow_fraction(r_km: np.ndarray, s_hat: np.ndarray, d_sun_km: float) -> float:
    """Fraction of the solar disc hidden by a spherical Earth (0 sunlit, 1 umbra).

    Conical geometry: apparent radii of Sun and Earth seen from the satellite and
    their angular separation; partial overlap by the circle-circle area formula.
    """
    r_sun_vec = s_hat * d_sun_km - r_km
    ds = np.linalg.norm(r_sun_vec)
    de = np.linalg.norm(r_km)
    a = math.asin(min(1.0, R_SUN_KM / ds))          # Sun apparent radius
    b = math.asin(min(1.0, RE / de))                # Earth apparent radius
    c = math.acos(np.clip(np.dot(r_sun_vec, -r_km) / (ds * de), -1, 1))
    if c >= a + b:
        return 0.0
    if c <= b - a:
        return 1.0
    if c <= a - b:
        return (b * b) / (a * a)
    x = (c * c + a * a - b * b) / (2 * c)
    y = math.sqrt(max(a * a - x * x, 0.0))
    area = a * a * math.acos(x / a) + b * b * math.acos((c - x) / b) - c * y
    return area / (math.pi * a * a)


def lvlh(r_km: np.ndarray, v_kms: np.ndarray):
    """Nominal-attitude body axes in ECI.

    geometry.yaml: +Z = zenith, -Z = nadir, +X ~ velocity, +Y = orbit normal.
    The configuration names +Y the 'orbit normal' axis. With Z = r_hat and
    X = h_hat x Z (along-track), the right-handed Y = Z x X equals +h_hat, the
    orbit angular-momentum direction. EOSAT-1's beta angle is negative all
    year, so the Sun lies on the -Y side, as subsystems/tcs.yaml states.
    """
    z = r_km / np.linalg.norm(r_km)
    h = np.cross(r_km, v_kms)
    h /= np.linalg.norm(h)
    x = np.cross(h, z)            # along-track, perpendicular to r, ~ velocity
    y = np.cross(z, x)            # = +h  (right-handed X, Y, Z)
    return x, y, z


def beta_angle_deg(r_km, v_kms, s_hat) -> float:
    h = np.cross(r_km, v_kms)
    h /= np.linalg.norm(h)
    return math.degrees(math.asin(float(np.dot(h, s_hat))))


# ---------------------------------------------------------------- IRBEM AE-8 / AP-8
def aep8_track(times: list[datetime], alt_km, lat_deg, lon_deg, energies_mev, which: str):
    """Integral flux (cm^-2 s^-1, omnidirectional) above each energy, AE-8/AP-8.

    which: 'emin', 'emax', 'pmin', 'pmax'. Returns array (n_points, n_energies);
    points outside the model's (B, L) domain return 0 (IRBEM's bad value).
    Array layout follows IRBEM's Fortran (column-major) declaration.
    """
    import spacepy.coordinates as spc
    import spacepy.irbempy as ib
    import spacepy.time as spt
    energies = list(energies_mev)
    out = []
    chunk = 20000
    for s in range(0, len(times), chunk):
        tt = times[s:s + chunk]
        n = len(tt)
        t = spt.Ticktock([x.strftime("%Y-%m-%dT%H:%M:%S") for x in tt], "ISO")
        y = spc.Coords(np.column_stack([alt_km[s:s + chunk], lat_deg[s:s + chunk],
                                        lon_deg[s:s + chunk]]), "GDZ", "sph", use_irbem=True)
        y.ticks = t
        keys = ("Kp Dst dens velo Pdyn ByIMF BzIMF G1 G2 G3 W1 W2 W3 W4 W5 W6 AL").split()
        dum = {k: [0] * n for k in keys}
        d = ib.prep_irbem(ticks=t, loci=y, omnivals=dum)
        dc = ib.prep_ctypes(d)
        nene_max, ntime_max = d["nalp_max"], d["ntime_max"]
        whichm = {"emin": 1, "emax": 2, "pmin": 3, "pmax": 4}[which]
        E = np.zeros((nene_max, 2))
        E[:len(energies), 0] = energies
        flux = np.empty((ntime_max, nene_max), np.float64)
        ib.irbemlib.fly_in_nasa_aeap1(
            ib.int4(n), dc["sysaxes"], ib.int4(whichm), ib.int4(3), ib.int4(len(energies)),
            E.ctypes.data_as(ctypes.POINTER((ib.real8 * 2) * nene_max)),
            dc["iyearsat"], dc["idoysat"], dc["utsat"], dc["xin1"], dc["xin2"], dc["xin3"],
            flux.ctypes.data_as(ctypes.POINTER((ib.real8 * ntime_max) * nene_max)))
        f = flux.ravel().reshape(nene_max, ntime_max)[:len(energies), :n].T.copy()
        f[np.isclose(f, d["badval"]) | ~np.isfinite(f)] = 0.0
        out.append(f)
    return np.vstack(out)


def lm_track(times, alt_km, lat_deg, lon_deg):
    """McIlwain Lm (IGRF, no external field) for locally mirroring particles."""
    import spacepy.coordinates as spc
    import spacepy.irbempy as ib
    import spacepy.time as spt
    t = spt.Ticktock([x.strftime("%Y-%m-%dT%H:%M:%S") for x in times], "ISO")
    y = spc.Coords(np.column_stack([alt_km, lat_deg, lon_deg]), "GDZ", "sph", use_irbem=True)
    y.ticks = t
    lm = np.asarray(ib.get_Lm(t, y, 90, extMag="0", intMag="IGRF")["Lm"], float).ravel()
    lm = np.abs(lm)            # IRBEM signs Lm negative where the drift shell is not closed
    lm[~np.isfinite(lm) | (lm > 1e3)] = 1e3   # bad value: open field line, polar cap
    return lm
