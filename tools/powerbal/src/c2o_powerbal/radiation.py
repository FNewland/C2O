"""Radiation degradation of GaAs/Ge cells by the JPL equivalent-fluence method.

Method (Tada et al. 1982, JPL Publication 82-69; Anspaugh 1996, JPL Publication
96-9): the trapped electron and proton environments are reduced to an annual
1 MeV electron equivalent fluence per shield thickness, read from the
handbook's tables for the orbit; the remaining factor of Isc, Voc, Pmax, Imp
or Vmp follows from the handbook's fits ``Y = sum a_i (ln phi)^i``.

Interpolation (as S3 ch. 4): log fluence against log thickness (the bare
column is joined linearly), log fluence linear in altitude, log fluence
linear in inclination between the 80 and 90 deg tables. A retrograde orbit uses
the prograde inclination 180 - i. Shield thickness is converted to fused
silica of 2.2 g/cm3 by areal density.

A fluence from tool T10 ``radenv`` can be given directly; the tables are the
fallback until T10 exists (TOOL_MAP section 4).
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

DATA = Path(__file__).resolve().parent / "data"
RHO_FUSED_SILICA = 2.2   # g/cm3, thickness basis of the tables
PARAMS = ("Isc", "Voc", "Pmax", "Imp", "Vmp")


@lru_cache(maxsize=None)
def tables(name: str = "anspaugh1996_gaas") -> dict:
    from .datafiles import verify
    verify(f"{name}.yaml")
    return yaml.safe_load((DATA / f"{name}.yaml").read_text(encoding="utf-8"))


def equivalent_thickness_cm(t_m: float, rho_g_cm3: float) -> float:
    """Fused-silica equivalent thickness (cm) of a layer ``t_m`` thick of density ``rho``."""
    return t_m * 100.0 * rho_g_cm3 / RHO_FUSED_SILICA


def interp_thickness(values, t_cm: float, mode: str = "loglog", thk=None) -> float:
    thk = np.asarray(thk if thk is not None else tables()["thickness_cm"], float)
    v = np.asarray(values, float)
    if mode == "linear":
        return float(np.interp(t_cm, thk, v))
    if t_cm <= thk[1]:
        return float(np.interp(t_cm, thk[:2], v[:2]))
    return float(np.exp(np.interp(np.log(t_cm), np.log(thk[1:]), np.log(v[1:]))))


def interp_linear(x: float, x0: float, y0: float, x1: float, y1: float) -> float:
    """Straight-line interpolation (Anspaugh's own worked example, handbook p. 9-8)."""
    return y0 + (x - x0) / (x1 - x0) * (y1 - y0)


def _loglin(lo: float, hi: float, w: float) -> float:
    return math.exp(math.log(lo) + w * (math.log(hi) - math.log(lo)))


def annual_fluence(kind: str, t_cm: float, alt_m: float, inc_rad: float,
                   mode: str = "loglog", name: str = "anspaugh1996_gaas") -> float:
    """Annual 1 MeV equivalent fluence (e/cm2/yr) for one table kind (e_max, p_pmax, ...)."""
    doc = tables(name)
    inc = math.degrees(inc_rad)
    if inc > 90.0:
        inc = 180.0 - inc
    incs = sorted(doc["tables"])
    if not incs[0] <= inc <= incs[-1]:
        raise ValueError(f"inclination {inc:.1f} deg outside the shipped tables {incs}")
    alt_km = alt_m / 1e3
    per_inc = {}
    for i in incs:
        tab = doc["tables"][i][kind]
        alts = sorted(tab)
        lo = max((a for a in alts if a <= alt_km), default=alts[0])
        hi = min((a for a in alts if a >= alt_km), default=alts[-1])
        flo = interp_thickness(tab[lo], t_cm, mode, doc["thickness_cm"])
        fhi = interp_thickness(tab[hi], t_cm, mode, doc["thickness_cm"])
        per_inc[i] = flo if hi == lo else _loglin(flo, fhi, (alt_km - lo) / (hi - lo))
    lo_i = max(i for i in incs if i <= inc)
    hi_i = min(i for i in incs if i >= inc)
    if lo_i == hi_i:
        return per_inc[lo_i]
    return _loglin(per_inc[lo_i], per_inc[hi_i], (inc - lo_i) / (hi_i - lo_i))


def mission_fluence(t_front_cm: float, alt_m: float, inc_rad: float, years: float,
                    param: str = "pmax", solar: str = "e_max", t_rear_cm: float | None = None,
                    mode: str = "loglog") -> dict:
    """Electron + proton 1 MeV equivalent fluence over ``years`` (front, plus rear if given)."""
    e = annual_fluence(solar, t_front_cm, alt_m, inc_rad, mode)
    p = annual_fluence(f"p_{param.lower()}", t_front_cm, alt_m, inc_rad, mode)
    tot = e + p
    if t_rear_cm is not None:
        e_r = annual_fluence(solar, t_rear_cm, alt_m, inc_rad, mode)
        p_r = annual_fluence(f"p_{param.lower()}", t_rear_cm, alt_m, inc_rad, mode)
        tot += e_r + p_r
    return {"total": years * tot, "electrons_front": years * e, "protons_front": years * p}


def remaining_factor(param: str, phi: float, cell: str = "ASEC", floor: bool = True,
                     name: str = "anspaugh1996_gaas") -> float:
    """Remaining factor of a cell parameter at 1 MeV fluence ``phi`` (e/cm2).

    ``floor``: below the fit range (1e13) the value at 1e13 is used, as S3 ch. 4
    does, because the ASEC fits turn over at low fluence.
    """
    fit = tables(name)["fits"]
    lo, hi = fit["valid_e_cm2"]
    if phi > hi * (1 + 1e-9):
        raise ValueError(f"fluence {phi:.3g} above the fit range {hi:.0e}")
    x = math.log(min(max(phi, lo) if floor else phi, hi))
    return float(sum(a * x ** k for k, a in enumerate(fit["cells"][cell][param])))


def fluence_for_rf(param: str, rf: float, cell: str = "ASEC") -> float:
    """Inverse of :func:`remaining_factor` on [1e13, 1e16] (bisection on ln phi)."""
    fit = tables()["fits"]
    lo, hi = (math.log(v) for v in fit["valid_e_cm2"])
    f = lambda x: remaining_factor(param, math.exp(x), cell, floor=False) - rf
    if f(lo) * f(hi) > 0:
        raise ValueError("remaining factor not reached in the fit range")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return math.exp(0.5 * (lo + hi))
