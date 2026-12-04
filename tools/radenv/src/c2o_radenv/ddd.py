"""Displacement damage: NIEL, displacement damage dose, equivalent fluences.

* NIEL: ECSS-E-HB-10-12A Tables 8-10, worst-case columns (``data/``).
* Solar cells (books/D3 Ch. 8): each side of a cell is a semi-infinite slab
  (path t/mu), straight-ahead CSDA through the coverglass (front) or the
  substrate (rear);
  DDD (MeV/g) = sum_sides 1/2 int dPhi/dE int_0^1 NIEL(E'(E, t/mu)) dmu dE.
  Equivalent 1 MeV electron fluence = DDD / NIEL_e(1 MeV) (linear NIEL
  hypothesis, ECSS-E-ST-10-12C 8.5.2.1a.1). Remaining power from a data sheet
  P/P0 versus 1 MeV fluence.
* Detectors: total non-ionising dose behind a solid sphere and the 10 MeV (or
  50 MeV) proton displacement-damage-equivalent fluence.

The equivalent 1 MeV electron fluence is the hand-off to T7 ``powerbal``.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from . import data, stopping



@lru_cache(maxsize=None)
def niel_table(particle: str, material: str) -> tuple[np.ndarray, np.ndarray]:
    d = data.yaml_doc("ecss_e_hb_10_12a_niel")
    key = {"p": "proton", "e": "electron"}[particle]
    return (np.array(d[key]["E_MeV"], float), np.array([float(v) for v in d[key][material]]))


def niel(E, particle: str, material: str):
    """NIEL (MeV cm2/g), log-log interpolation, held at the end values outside the table."""
    tE, tv = niel_table(particle, material)
    E = np.asarray(E, float)
    v = np.exp(np.interp(np.log(np.clip(E, tE[0], tE[-1])), np.log(tE), np.log(tv)))
    return np.where(E > 0, v, 0.0)


def niel_e_1mev(material: str = "GaAs") -> float:
    return float(niel(1.0, "e", material))


def _cut(particle: str) -> float:
    # protons that stop inside the cell count above 0.1 MeV (held at the 1 MeV NIEL);
    # electrons below the 0.2 MeV table floor count as zero (books/D3 Ch. 8)
    return 0.1 if particle == "p" else 0.2


def slab_ddd(spectrum, t_g_cm2: float, shield: str, material: str = "GaAs", nmu: int = 200) -> float:
    """DDD (MeV/g) behind one semi-infinite slab side of areal density t of ``shield``
    (a NIST material) for a fluence spectrum (protons 'p'/'s' or electrons 'e')."""
    part = "e" if spectrum.particle == "e" else "p"
    T = stopping.table("estar" if part == "e" else "pstar", shield)
    Eg, dF, _ = spectrum.differential()
    mu = (np.arange(nmu) + 0.5) / nmu
    tot = 0.0
    for m in mu:
        Er = T.residual(Eg, t_g_cm2 / m)
        v = np.where(Er > _cut(part), niel(Er, part, material), 0.0)
        tot += np.trapezoid(dF * v, Eg)
    return 0.5 * tot / nmu


def cell_ddd(env: dict, front_g_cm2: float, rear_g_cm2: float, front: str = "Pyrex",
             rear: str = "Al", material: str = "GaAs") -> dict:
    """Front (coverglass) + rear (substrate) DDD for the trapped p, solar p and
    trapped e fluences of ``env`` (see ``dose.environment``)."""
    comp = {k: {"front": slab_ddd(env[k], front_g_cm2, front, material),
                "rear": slab_ddd(env[k], rear_g_cm2, rear, material)} for k in ("p", "s", "e")}
    total = sum(v["front"] + v["rear"] for v in comp.values())
    phi = total / niel_e_1mev(material)
    return {"components_MeV_g": comp, "DDD_MeV_g": total, "phi_1MeV_eq_cm2": phi,
            "share": {k: (v["front"] + v["rear"]) / total for k, v in comp.items()}}


class CellDegradation:
    """Remaining power factor versus 1 MeV electron fluence from a data sheet."""

    def __init__(self, fluence_cm2, pmax_ratio):
        self.phi = np.asarray(fluence_cm2, float)
        self.rf = np.asarray(pmax_ratio, float)
        if self.phi[0] != 0 or abs(self.rf[0] - 1) > 1e-9:
            raise ValueError("the data sheet starts at BOL: fluence 0, factor 1")

    @classmethod
    def from_vmp_imp(cls, fluence_cm2, vmp, imp) -> "CellDegradation":
        p = np.asarray(vmp, float) * np.asarray(imp, float)
        return cls(fluence_cm2, p / p[0])

    def remaining(self, phi: float) -> float:
        """Linear in fluence up to the first data point, then linear in log10(fluence)."""
        phi = float(phi)
        if phi <= self.phi[1]:
            return float(1 - (1 - self.rf[1]) * phi / self.phi[1])
        return float(np.interp(np.log10(phi), np.log10(self.phi[1:]), self.rf[1:]))

    def fit_log(self):
        """Fit P/P0 = 1 - C log10(1 + phi/phi_x); returns (C, phi_x, max residual)."""
        from scipy.optimize import curve_fit
        f = lambda phi, C, px: 1 - C * np.log10(1 + phi / px)  # noqa: E731
        popt, _ = curve_fit(f, self.phi, self.rf, p0=(0.2, 1e14))
        return float(popt[0]), float(popt[1]), float(np.max(np.abs(f(self.phi, *popt) - self.rf)))


def sphere_tnid(env: dict, x_g_cm2: float, material: str = "Si") -> float:
    """Total non-ionising dose (MeV/g) at the centre of an Al solid sphere."""
    pAl, eAl = stopping.table("pstar", "Al"), stopping.table("estar", "Al")
    tot = 0.0
    for k in ("p", "s"):
        Eg, dF, _ = env[k].differential()
        Er = pAl.residual(Eg, x_g_cm2)
        tot += np.trapezoid(dF * np.where(Er > 0.1, niel(Er, "p", material), 0), Eg)
    Eg, dF, _ = env["e"].differential()
    Er = eAl.residual(Eg, x_g_cm2)
    tot += np.trapezoid(dF * np.where(Er > 0.2, niel(Er, "e", material), 0), Eg)
    return float(tot)


def ddef(tnid_mev_g: float, E_ref_mev: float = 10.0, material: str = "Si") -> float:
    """Displacement-damage-equivalent fluence of protons at ``E_ref_mev``."""
    return tnid_mev_g / float(niel(E_ref_mev, "p", material))
