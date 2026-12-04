"""Neutral density and composition models (SI in, SI out).

Models, selected by name in case files and functions:

``table``
    NRLMSIS 2.1 global mean, Ap 15, shipped as ``data/nrlmsis21_global_mean_ap15.csv``
    (100-810 km every 10 km, F10.7 = 65-260 sfu). Interpolation is the one of
    books/D3 ``analysis/ch14_lifetime.py`` ``rho_msis``: linear in F10.7 between grid
    rows (clamped to the grid), then linear in altitude on log density; above
    810 km the top scale height is extended. Composition and temperature come
    from the same table (log-linear for number densities, linear for T).
``spacecdf``
    SpaceCDF's NRLMSIS 2.1 global mean (Ap 12, 150-720 km) imported from
    ``spacecdf_common.physics.disposal.density_kg_m3`` (MIT). Optional: needs the
    ``design/packages/spacecdf-common`` package.
``cira72``
    Exponential atmosphere fitted to CIRA-72 (Vallado Table 8-4), mean activity,
    times an optional ``scale`` (EOSAT-1 ``prop.yaml`` uses 0.35 for solar minimum).
``pymsis``
    Full NRLMSIS 2.1 at a point (optional extra, :mod:`c2o_orbenv.msis`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from . import datafiles

#: atomic masses (u) of the species in the table (IUPAC standard atomic weights)
AMU = 1.66053906660e-27
MASS_U = {"O": 15.999, "N2": 28.014, "O2": 31.998, "He": 4.003, "H": 1.008, "N": 14.007}
M_O = MASS_U["O"] * AMU
SPECIES = tuple(MASS_U)
MODELS = ("table", "spacecdf", "cira72", "pymsis")


class ModelError(ValueError):
    pass


@dataclass(frozen=True)
class GlobalMeanTable:
    alts_km: np.ndarray            # (nh,)
    f107: np.ndarray               # (nf,)
    data: dict                     # name -> (nf, nh): log for rho and species, linear for T
    source: str

    @classmethod
    @lru_cache(maxsize=1)
    def shipped(cls) -> "GlobalMeanTable":
        p = datafiles.path_of("nrlmsis21_global_mean_ap15")
        lines = p.read_text(encoding="utf-8").splitlines()
        head = [ln for ln in lines if not ln.startswith("#")][0].split(",")
        arr = np.loadtxt(p, delimiter=",", comments="#", skiprows=2)
        fs = np.unique(arr[:, 1])
        hs = np.unique(arr[:, 0])
        nf, nh = len(fs), len(hs)
        data = {}
        for j, name in enumerate(head[2:], start=2):
            col = arr[:, j].reshape(nf, nh)
            data[name] = col.copy() if name == "T" else np.log(np.maximum(col, 1e-300))
        return cls(hs, fs, data, datafiles.entry("nrlmsis21_global_mean_ap15")["source"])

    def _row(self, name: str, f107: float) -> np.ndarray:
        fg = self.f107
        f = min(max(float(f107), fg[0]), fg[-1])
        j = int(np.searchsorted(fg, f) - 1)
        j = max(0, min(j, len(fg) - 2))
        w = (f - fg[j]) / (fg[j + 1] - fg[j])
        tab = self.data[name]
        return (1 - w) * tab[j] + w * tab[j + 1]

    def _eval(self, name: str, h_m, f107: float):
        row = self._row(name, f107)
        h = np.asarray(h_m, float) / 1e3
        hs = self.alts_km
        val = np.interp(h, hs, row)
        if name != "T":
            top = (hs[-1] - hs[-2]) / (row[-2] - row[-1])      # top scale height, km
            val = np.where(h > hs[-1], row[-1] - (h - hs[-1]) / top, val)
            val = np.exp(val)
        return float(val) if np.ndim(val) == 0 else val

    def rho(self, h_m, f107: float):
        """Mass density (kg/m^3) at geodetic height ``h_m`` (m) for F10.7 = 81-day mean."""
        return self._eval("rho", h_m, f107)

    def number_density(self, species: str, h_m, f107: float):
        if species not in SPECIES:
            raise ModelError(f"species must be one of {SPECIES}")
        return self._eval(species, h_m, f107)

    def temperature(self, h_m, f107: float):
        return self._eval("T", h_m, f107)

    def composition(self, h_m: float, f107: float) -> dict:
        """Number densities, number and mass fractions, temperature at one point."""
        n = {k: float(self.number_density(k, h_m, f107)) for k in SPECIES}
        ntot = sum(n.values())
        mtot = sum(n[k] * MASS_U[k] for k in SPECIES)
        return {"rho": float(self.rho(h_m, f107)), "T": float(self.temperature(h_m, f107)),
                "n": n, "n_total": ntot,
                "number_fraction": {k: n[k] / ntot for k in SPECIES},
                "mass_fraction": {k: n[k] * MASS_U[k] / mtot for k in SPECIES}}


def table() -> GlobalMeanTable:
    return GlobalMeanTable.shipped()


@lru_cache(maxsize=1)
def _cira_rows() -> tuple[tuple[float, float, float], ...]:
    doc = datafiles.read_yaml("cira72_exponential")
    return tuple((float(a), float(b), float(c)) for a, b, c in doc["rows"])


def cira72_density(h_m: float, scale: float = 1.0) -> float:
    """CIRA-72 exponential atmosphere (Vallado Table 8-4), kg/m^3, times ``scale``."""
    h = h_m / 1e3
    rows = _cira_rows()
    base = rows[0]
    for row in rows:
        if h >= row[0]:
            base = row
    h0, r0, hs = base
    return scale * r0 * math.exp(-(h - h0) / hs)


def spacecdf_available() -> bool:
    try:
        from spacecdf_common.physics import disposal  # noqa: F401
        return True
    except ImportError:
        return False


def spacecdf_density(h_m: float, f107: float) -> float:
    """SpaceCDF's NRLMSIS 2.1 global mean, Ap 12 (``disposal.density_kg_m3``)."""
    try:
        from spacecdf_common.physics.disposal import density_kg_m3
    except ImportError as exc:  # pragma: no cover - environment
        raise ModelError("model 'spacecdf' needs spacecdf-common (design/packages/spacecdf-common)") from exc
    return float(density_kg_m3(h_m / 1e3, f107))


def density_function(model: str = "table", scale: float = 1.0, ap: float = 15.0):
    """Return ``rho(h_m, f107) -> kg/m^3`` for a named model."""
    if model == "table":
        t = table()
        return lambda h, f: t.rho(h, f)
    if model == "spacecdf":
        return spacecdf_density
    if model == "cira72":
        return lambda h, f: cira72_density(h, scale)
    if model == "pymsis":
        from . import msis
        alts = np.arange(100.0, 811.0, 10.0)

        @lru_cache(maxsize=64)
        def prof(f):
            return np.log(msis.global_mean_profile(alts, f, ap)["rho"])

        return lambda h, f: float(math.exp(np.interp(h / 1e3, alts, prof(float(f)))))
    raise ModelError(f"density model must be one of {MODELS}")


def scale_height(rho_fn, h_m: float, f107: float, dh_m: float = 5e3) -> float:
    """Local density scale height H = -dh / d ln(rho) by a central difference (m)."""
    lo, hi = rho_fn(h_m - dh_m, f107), rho_fn(h_m + dh_m, f107)
    return 2 * dh_m / math.log(lo / hi)


def ratio(model_a, model_b, h_m: float, f107: float) -> float:
    return density_function(model_a)(h_m, f107) / density_function(model_b)(h_m, f107)
