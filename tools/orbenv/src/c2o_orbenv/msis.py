"""Optional NRLMSIS route through ``pymsis`` (MIT wrapper; extra ``[msis]``).

The NRLMSIS 2.x Fortran source carries NRL's non-commercial-use condition.
``pymsis`` downloads and compiles it when the user installs it; this package
never ships the model. It ships only derived tables (global means, one EOSAT-1
track sample) made by the functions below, as TOOL_MAP section 5 item 5 allows.

Every function here imports ``pymsis`` lazily and raises :class:`MsisUnavailable`
when it is not installed, so the rest of the tool runs without it.

Conventions follow pymsis: altitudes in km, longitudes and latitudes in degrees,
F10.7 in sfu (``f107`` = previous-day value, ``f107a`` = 81-day mean; the
scenario runs set both to the same number), ``ap`` the seven-element vector
filled with one daily Ap. Outputs are converted to SI (kg/m^3, m^-3, K).
"""
from __future__ import annotations

import numpy as np

#: species columns returned by :func:`point` and :func:`global_mean_profile`
SPECIES = ("O", "N2", "O2", "He", "H", "N")
_VAR = {"rho": "MASS_DENSITY", "O": "O", "N2": "N2", "O2": "O2", "He": "HE", "H": "H",
        "N": "N", "Ar": "AR", "T": "TEMPERATURE"}
#: the four 2026 dates (equinoxes and solstices, 12 UT) of the D3 global means
GLOBAL_MEAN_DATES = ("2026-03-20T12:00", "2026-06-21T12:00", "2026-09-22T12:00",
                     "2026-12-21T12:00")


class MsisUnavailable(ImportError):
    pass


def _pymsis():
    try:
        import pymsis  # noqa: F401
    except ImportError as exc:  # pragma: no cover - depends on the environment
        raise MsisUnavailable("pymsis is not installed: pip install c2o-orbenv[msis] "
                              "(NRLMSIS 2.x is NRL's code, non-commercial use)") from exc
    return pymsis


def available() -> bool:
    try:
        _pymsis()
        return True
    except MsisUnavailable:
        return False


def version() -> str:
    return getattr(_pymsis(), "__version__", "?")


def _unpack(out: np.ndarray) -> dict[str, np.ndarray]:
    pm = _pymsis()
    return {k: out[..., getattr(pm.Variable, v)] for k, v in _VAR.items()}


def point(dates, lons, lats, alts_km, f107: float, ap: float = 15.0, f107a: float | None = None,
          version: float = 2.1) -> dict[str, np.ndarray]:
    """Point-by-point (track) evaluation; the four arrays have the same length."""
    pm = _pymsis()
    dates = np.asarray(dates, dtype="datetime64[s]").ravel()
    n = len(dates)
    f107a = f107 if f107a is None else f107a
    out = pm.calculate(dates, np.asarray(lons, float).ravel(), np.asarray(lats, float).ravel(),
                       np.asarray(alts_km, float).ravel(), f107s=np.full(n, float(f107)),
                       f107as=np.full(n, float(f107a)), aps=np.full((n, 7), float(ap)),
                       version=version)
    return _unpack(np.asarray(out).reshape(n, -1))


def raw_single(date: str, lon: float, lat: float, alt_km: float, f107: float, f107a: float,
               ap: float, version: float = 2.1, variable: str = "rho") -> float:
    """One pymsis call with the inputs of a published test vector (benchmarks)."""
    pm = _pymsis()
    out = pm.calculate(np.array([date], dtype="datetime64[m]"), float(lon), float(lat),
                       float(alt_km), f107s=[float(f107)], f107as=[float(f107a)],
                       aps=[[float(ap)] * 7], version=version)
    return float(_unpack(np.asarray(out).reshape(1, -1))[variable][0])


def global_mean_profile(alts_km, f107: float, ap: float = 15.0, version: float = 2.1,
                        dates=GLOBAL_MEAN_DATES, dlat: float = 5.0, dlon: float = 15.0
                        ) -> dict[str, np.ndarray]:
    """Cos-latitude-weighted global mean over a lat/lon grid and the given dates.

    The D3 method (analysis/ch14_lifetime.py ``global_mean``, ch10_ao_fluence.py
    ``global_profiles``): latitudes -87.5..87.5 step 5, longitudes 0..345 step
    15, four 2026 dates at 12 UT, F10.7 daily = 81-day mean, one Ap.
    """
    pm = _pymsis()
    alts = np.asarray(alts_km, float)
    lats = np.arange(-90.0 + dlat / 2, 90.0, dlat)
    lons = np.arange(0.0, 360.0, dlon)
    d = np.array(list(dates), dtype="datetime64[m]")
    nd = len(d)
    out = pm.calculate(d, lons, lats, alts, f107s=np.full(nd, float(f107)),
                       f107as=np.full(nd, float(f107)), aps=np.full((nd, 7), float(ap)),
                       version=version)
    w = np.cos(np.radians(lats))[None, None, :, None]
    norm = w.sum() * nd * len(lons)
    res = {}
    for k, arr in _unpack(out).items():
        arr = np.nan_to_num(arr, nan=0.0)
        res[k] = (arr * w).sum(axis=(0, 1, 2)) / norm
    return res
