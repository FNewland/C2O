"""Density models for the lifetime analyses.

* ``cira72``  - CIRA-72 exponential table (``data/cira72_exponential.yaml``), mean activity,
  times a scale factor: the configuration's method (prop.yaml: x0.35 solar minimum, x1.136
  design case at F10.7 ~ 150).
* ``cira72_f107`` - the same table scaled by k(F) = k_min exp(s (F - F_min)), the log-linear law
  through prop.yaml's two anchors (books/L2 Chapter 5 "model A"); k = 1 at F = 141.4.
* ``nrlmsis_table`` - SpaceCDF's NRLMSIS 2.1 global-mean table (150-720 km, F10.7 65-230,
  Ap 12), log-linear in F10.7 and altitude, held constant above 720 km, with the CIRA-72 shape
  joined continuously below 150 km (books/L2 Chapter 5 "model B").
* ``exponential`` - a single exponential layer, for the closed-form benchmark.

Every function takes geometric altitude in metres and returns kg/m^3.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from ._core import manifest
from . import spacecdf

#: prop.yaml anchors of the activity scaling of the CIRA-72 mean table
K_SOLMIN, F_SOLMIN = 0.35, 70.0
K_DESIGN, F_DESIGN = 1.136, 150.0


@lru_cache(maxsize=1)
def _cira():
    doc = manifest().load_yaml("cira72_exponential", "c2o.compliance.atmosphere/1")
    rows = np.array(doc["rows"], dtype=float)
    return rows[:, 0] * 1e3, rows[:, 1], rows[:, 2] * 1e3


def cira72(h_m, scale: float = 1.0):
    """CIRA-72 exponential density at altitude ``h_m`` (m) times ``scale`` (vectorised)."""
    h0, r0, hs = _cira()
    h = np.clip(np.asarray(h_m, dtype=float), 0.0, 1.0e6)
    i = np.clip(np.searchsorted(h0, h, side="right") - 1, 0, len(h0) - 1)
    return scale * r0[i] * np.exp(-(h - h0[i]) / hs[i])


def activity_slope(k_min: float = K_SOLMIN, f_min: float = F_SOLMIN,
                   k_design: float = K_DESIGN, f_design: float = F_DESIGN) -> float:
    """s of k(F) = k_min exp(s (F - F_min)) through the two prop.yaml anchors, per sfu."""
    return math.log(k_design / k_min) / (f_design - f_min)


def k_activity(f107: float, k_min: float = K_SOLMIN, f_min: float = F_SOLMIN,
               k_design: float = K_DESIGN, f_design: float = F_DESIGN) -> float:
    """Scale of the CIRA-72 mean table at F10.7 = ``f107`` (log-linear through the anchors)."""
    return k_min * math.exp(activity_slope(k_min, f_min, k_design, f_design) * (f107 - f_min))


def f107_at_unit_scale(k_min: float = K_SOLMIN, f_min: float = F_SOLMIN,
                       k_design: float = K_DESIGN, f_design: float = F_DESIGN) -> float:
    """F10.7 at which k(F) = 1 (the mean table): 141.4 sfu with the prop.yaml anchors."""
    return f_min + math.log(1.0 / k_min) / activity_slope(k_min, f_min, k_design, f_design)


def cira72_f107(h_m, f107: float):
    return cira72(h_m, k_activity(f107))


@lru_cache(maxsize=1)
def _msis():
    d = spacecdf.disposal()
    f = np.array([float(x) for x, _ in d._LOG_RHO])
    a = np.array(d._ALTS, dtype=float) * 1e3
    lg = np.array([list(row) for _, row in d._LOG_RHO], dtype=float)
    return f, a, lg


def _msis_column(f107: float) -> np.ndarray:
    """log10 density at the table altitudes for F10.7 (linear in F10.7, clamped to 65-230)."""
    tf, _, tl = _msis()
    f = min(max(float(f107), tf[0]), tf[-1])
    i = min(int(np.searchsorted(tf, f, side="right")) - 1, len(tf) - 2)
    w = (f - tf[i]) / (tf[i + 1] - tf[i])
    return tl[i] + w * (tl[i + 1] - tl[i])


def nrlmsis_table(h_m, f107: float):
    """SpaceCDF NRLMSIS 2.1 global-mean table with the CIRA-72 shape joined below 150 km."""
    _, ta, _ = _msis()
    col = _msis_column(f107)
    h = np.asarray(h_m, dtype=float)
    hi = 10.0 ** np.interp(np.clip(h, ta[0], ta[-1]), ta, col)
    lo = cira72(h) * (10.0 ** col[0]) / _CIRA150()
    return np.where(h >= ta[0], hi, lo)


@lru_cache(maxsize=1)
def _CIRA150() -> float:
    return float(cira72(150e3))


def spacecdf_density(h_m, f107: float):
    """SpaceCDF's own ``density_kg_m3`` (log-linear extrapolation outside 150-720 km)."""
    d = spacecdf.disposal()
    h = np.atleast_1d(np.asarray(h_m, dtype=float))
    out = np.array([d.density_kg_m3(x / 1e3, f107) for x in h])
    return out if np.ndim(h_m) else float(out[0])


@dataclass(frozen=True)
class Exponential:
    """Single exponential layer rho = rho0 exp(-(h - h0)/H) (closed-form benchmark)."""
    rho0: float
    h0: float
    H: float

    def __call__(self, h_m, _t=None):
        return self.rho0 * np.exp(-(np.asarray(h_m, dtype=float) - self.h0) / self.H)


MODELS = ("cira72", "cira72_f107", "nrlmsis_table", "spacecdf")
