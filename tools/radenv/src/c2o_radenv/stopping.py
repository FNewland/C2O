"""Range-energy relations, stopping powers and LET (NIST PSTAR / ESTAR / ASTAR).

Straight-ahead continuous-slowing-down approximation (CSDA): a particle of
energy E crossing an areal density t leaves with E' where R(E') = R(E) - t.
Tables are the NIST web-program outputs shipped in ``data/`` (default energy
grids); interpolation is linear in log-log, as in books/D3 Chapter 5.

Units: energies MeV (per nucleon for ions), stopping power MeV cm2/g, ranges
and areal densities g/cm2, LET MeV cm2/mg (see ``runits``).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import data
from .runits import RAD_PER_MEV_G

ME_C2 = 0.51099895        # MeV, electron rest energy (CODATA 2018)
MP_C2 = 938.27208816      # MeV, proton rest energy
K_BETHE = 0.307075        # MeV cm2/mol, 4 pi N_A r_e^2 m_e c^2
E_CHARGE = 1.602176634e-19
W_SI_EV = 3.6             # eV per electron-hole pair in Si
RHO_SI = 2.329            # g/cm3 (NIST)

#: NIST material numbers of the shipped tables.
MATERIALS = {"Al": "013", "Si": "014", "W": "074", "Ta": "073", "Pyrex": "169",
             "SiO2": "245", "PE": "221", "GaAs": "167"}
#: Bethe inputs (Z/A, mean excitation energy eV), ICRU 37/49 as used by NIST.
BETHE = {"Al": (13 / 26.9815, 166.0), "Si": (14 / 28.0855, 173.0)}


class Table:
    """One NIST table. ``prog`` is ``pstar`` (protons), ``estar`` (electrons)
    or ``astar`` (alphas); ``mat`` a key of :data:`MATERIALS`."""

    def __init__(self, prog: str, mat: str):
        if mat not in MATERIALS:
            raise KeyError(f"no NIST table for material {mat!r}; known {sorted(MATERIALS)}")
        name = f"nist_{prog}_{MATERIALS[mat]}"
        try:
            a = data.table(name)
        except KeyError:
            raise KeyError(f"{prog.upper()} has no shipped table for {mat}") from None
        self.prog, self.mat, self.name = prog, mat, name
        self.E = a[:, 0]
        self.S = a[:, 3]
        self.R = a[:, 4]
        if prog in ("pstar", "astar"):
            self.Se, self.Sn, self.Rp = a[:, 1], a[:, 2], a[:, 5]
            self.Srad = np.zeros_like(self.E)
            self.Y = np.zeros_like(self.E)
        else:
            self.Se, self.Srad, self.Y = a[:, 1], a[:, 2], a[:, 5]
            self.Rp = None
        self.lE, self.lR = np.log(self.E), np.log(self.R)

    def range(self, E):
        """CSDA range (g/cm2) at energy E (MeV)."""
        return np.exp(np.interp(np.log(E), self.lE, self.lR))

    def proj_range(self, E):
        if self.Rp is None:
            raise ValueError("ESTAR gives no projected range")
        return np.exp(np.interp(np.log(E), self.lE, np.log(self.Rp)))

    def energy(self, R):
        """Inverse of :meth:`range`: energy (MeV) whose CSDA range is R (g/cm2)."""
        return np.exp(np.interp(np.log(R), self.lR, self.lE))

    def stopping(self, E, kind: str = "tot"):
        """Mass stopping power (MeV cm2/g): ``tot`` or ``el`` (electronic/collision)."""
        col = {"tot": self.S, "el": self.Se}[kind]
        return np.exp(np.interp(np.log(E), self.lE, np.log(col)))

    def radiation_yield(self, E):
        return np.interp(np.log(E), self.lE, self.Y)

    def residual(self, E, t):
        """Energy left after an areal density t (g/cm2); 0 if the particle stops."""
        E = np.asarray(E, float)
        R = self.range(E)
        out = np.zeros_like(E)
        m = R > t
        out[m] = self.energy(R[m] - t)
        return out

    def threshold(self, t):
        """Minimum energy (MeV) to cross t g/cm2 (CSDA)."""
        return float(self.energy(t))


@lru_cache(maxsize=None)
def table(prog: str, mat: str) -> Table:
    return Table(prog, mat)


def protons(mat: str = "Al") -> Table:
    return table("pstar", mat)


def electrons(mat: str = "Al") -> Table:
    return table("estar", mat)


def bethe_proton(E, mat: str = "Al"):
    """Bethe electronic mass stopping power of a proton (MeV cm2/g), no shell or
    density corrections (within a few per cent of PSTAR from ~5 MeV to ~1 GeV).
    Independent second route for the PSTAR tables."""
    ZA, I_eV = BETHE[mat]
    I_mev = I_eV * 1e-6
    g = 1 + np.asarray(E, float) / MP_C2
    b2 = 1 - 1 / g ** 2
    r = ME_C2 / MP_C2
    tmax = 2 * ME_C2 * b2 * g ** 2 / (1 + 2 * g * r + r ** 2)
    arg = 2 * ME_C2 * b2 * g ** 2 * tmax / I_mev ** 2
    return K_BETHE * ZA / b2 * (0.5 * np.log(arg) - b2)


def let_si(E_p):
    """LET of a proton in Si (MeV cm2/mg) from PSTAR electronic stopping."""
    return table("pstar", "Si").stopping(E_p, "el") / 1000.0


def let_to_charge_pc_per_um(let_mev_cm2_mg, w_ev: float = W_SI_EV, rho: float = RHO_SI):
    """Charge deposited per micrometre of Si track (pC/um)."""
    dE_mev_per_um = np.asarray(let_mev_cm2_mg, float) * 1000.0 * rho * 1e-4
    return dE_mev_per_um * 1e6 / w_ev * E_CHARGE * 1e12


def mev_per_pc(w_ev: float = W_SI_EV) -> float:
    """Energy deposited per pC of collected charge (MeV/pC); ECSS-E-HB-10-12A eq. 15: 22.5."""
    return 1.0 / (1e6 / w_ev * E_CHARGE * 1e12)


def fluence_to_dose_rad(phi_cm2, S_mev_cm2_g):
    """Dose (rad) = 1.602e-8 x fluence (cm^-2) x stopping power (MeV cm2/g)."""
    return np.asarray(phi_cm2, float) * np.asarray(S_mev_cm2_g, float) * RAD_PER_MEV_G


def integrate_stopping(E0: float, t: float, mat: str = "Al", n: int = 20000) -> float:
    """Residual energy by explicit integration of dE/dx = -S(E) (second route to
    :meth:`Table.residual`). Returns 0 if the particle stops."""
    T = table("pstar", mat)
    E = float(E0)
    dx = t / n
    for _ in range(n):
        E -= float(T.stopping(E)) * dx
        if E <= T.E[0]:
            return 0.0
    return E


@lru_cache(maxsize=None)
def mu_en_si(E_mev: float = 0.3) -> float:
    """Mass energy-absorption coefficient of Si (cm2/g), NIST X-ray table."""
    a = data.table("nist_xray_z14")
    a = a[a[:, 0] >= 0.01]
    return float(np.exp(np.interp(math.log(E_mev), np.log(a[:, 0]), np.log(a[:, 2]))))
