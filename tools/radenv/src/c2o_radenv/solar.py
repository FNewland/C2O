"""Solar energetic protons: ESP fluence, years of high activity, geomagnetic cutoff.

* ESP model (ECSS-E-ST-10-04C Rev.1 Annex B.6, Tables B-8 and B-9): the total
  fluence above E in T active years is lognormal with
  sigma^2 = ln(1 + Phi_RV / T), mu = ln(T Phi_mean) - sigma^2 / 2; the fluence
  at confidence ``cl`` is exp(mu + sigma z_cl).
* Active years (Annex B.1, eq. B-1): cycle-n maximum at 2013.5 + 11 (n - 24),
  active from 2.5 yr before to 4.5 yr after.
* Vertical Stormer cutoff Pc = 16 / L^2 GV (eq. B-14); storm-time reduction
  dPc/Pc = 0.54 exp(-Pc / 2.9) (eq. B-15). Orbit-average transmission at
  energy E = fraction of the samples whose cutoff is below the proton rigidity.

The data live in ``data/ecss_e_st_10_04c_esp.yaml`` (clause and status).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from scipy.special import erfinv

from . import data
from .spectra import Spectrum

M_P_MEV = 938.272          # proton rest energy used in the rigidity formula (SPENVIS)


@lru_cache(maxsize=None)
def _esp() -> dict:
    return data.yaml_doc("ecss_e_st_10_04c_esp")


def esp_energies() -> list[float]:
    d = _esp()
    return sorted([float(k) for k in d["table_b8"]] + [float(k) for k in d["table_b9"]])


def esp_fluence(E_mev: float, active_years: float, cl: float) -> float:
    """ESP fluence (cm^-2) above ``E_mev`` exceeded with probability 1 - ``cl`` in
    ``active_years`` years of high activity. ``E_mev`` must be a Table B-8 or B-9 energy."""
    d = _esp()
    if not 0.0 < cl < 1.0:
        raise ValueError("confidence level is a fraction in (0, 1)")
    if active_years <= 0:
        return 0.0
    key = int(round(E_mev))
    if abs(E_mev - key) > 1e-9:
        raise ValueError(f"ESP is tabulated at integer energies; {E_mev} MeV is not one")
    if key in d["table_b9"]:
        return float(d["table_b9"][key]) * esp_fluence(100.0, active_years, cl)
    if key not in d["table_b8"]:
        raise ValueError(f"{E_mev} MeV is not in ESP Table B-8 or B-9")
    mean, rv = (float(x) for x in d["table_b8"][key])
    s2 = math.log(1 + rv / active_years)
    mu = math.log(active_years * mean) - s2 / 2
    z = math.sqrt(2) * erfinv(2 * cl - 1)
    return math.exp(mu + math.sqrt(s2) * z)


def cycle_max_year(cycle: int = 25) -> float:
    c = _esp()["cycle_max"]
    return c["ref_year"] + c["period_yr"] * (cycle - c["ref_cycle"])


def active_years(t0_year: float, t1_year: float, cycle: int = 25) -> float:
    """Years of high solar activity inside [t0, t1] (decimal years), Annex B.1."""
    c = _esp()["cycle_max"]
    ymax = cycle_max_year(cycle)
    a0, a1 = ymax - c["active_before_yr"], ymax + c["active_after_yr"]
    return max(0.0, min(t1_year, a1) - max(t0_year, a0))


def proton_rigidity_gv(E_mev):
    """Rigidity (GV) of a proton of kinetic energy E (MeV)."""
    E = np.asarray(E_mev, float)
    return np.sqrt(E * (E + 2 * M_P_MEV)) / 1000.0


def ion_rigidity_gv(T_mev_per_n, A: float, Z: float, m_n_mev: float = 931.494):
    T = np.asarray(T_mev_per_n, float)
    return (A / Z) * np.sqrt(T * (T + 2 * m_n_mev)) / 1000.0


def stormer_cutoff_gv(L, storm: bool = False):
    """Vertical cutoff rigidity (GV) at McIlwain L; open lines (L >= 900 or inf) -> 0."""
    L = np.asarray(L, float)
    s = _esp()["stormer"]
    with np.errstate(divide="ignore", invalid="ignore"):
        pc = np.where(np.isfinite(L) & (L < 900), s["constant_gv"] / L ** 2, 0.0)
    if storm:
        pc = pc * (1 - s["storm_a"] * np.exp(-pc / s["storm_b_gv"]))
    return pc


def transmission(E_mev, L_samples, storm: bool = False):
    """Orbit-average geomagnetic transmission of protons at E (fraction of samples
    whose vertical cutoff is below the proton rigidity). No Earth-shadow factor
    (books/D3 Ch. 6 convention; Ch. 4 adds one)."""
    pc = stormer_cutoff_gv(L_samples, storm)
    R = np.atleast_1d(proton_rigidity_gv(E_mev))
    return np.array([np.mean(pc < r) for r in R])


def eosat1_L() -> np.ndarray:
    """McIlwain L at the 10 080 samples of the 7-day EOSAT-1 track (shipped table)."""
    return data.table("eosat1_lshell")[:, 0]


def solar_fluence(active_yr: float, cl: float, L_samples=None, storm: bool = False,
                  label: str = "") -> Spectrum:
    """ESP integral fluence spectrum at the Table B-8/B-9 energies, multiplied by
    the orbit-average transmission when ``L_samples`` are given."""
    E = np.array(esp_energies())
    F = np.array([esp_fluence(e, active_yr, cl) for e in E])
    notes = [f"ESP {cl:.0%} confidence, {active_yr:.3g} active years (ECSS-E-ST-10-04C Rev.1 B.6)"]
    if L_samples is not None:
        F = F * transmission(E, L_samples, storm)
        notes.append("x orbit-average Stormer transmission 16/L^2 GV" + (" (storm, eq. B-15)" if storm else ""))
    return Spectrum(E, F, "s", "fluence", label or f"ESP {cl:.0%}", "ECSS-E-ST-10-04C Rev.1", notes)


def table_i4_check() -> list[dict]:
    """The model against its own published Table I-4 (the benchmark of this module)."""
    out = []
    for E, cl, yrs, ref in _esp()["table_i4"]:
        ref = float(ref)
        got = esp_fluence(float(E), float(yrs), cl / 100.0)
        out.append({"E_MeV": E, "cl_pct": cl, "years": yrs, "published": ref, "computed": got,
                    "error_pct": 100 * (got / ref - 1)})
    return out
