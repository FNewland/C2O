#!/usr/bin/env python3
"""D3 Chapter 5 -- radiation interactions with matter: stopping power, range,
residual energy and LET, with the EOSAT-1 wall worked example.

Data: NIST PSTAR / ESTAR / ASTAR tables (Berger et al., ICRU Reports 37 and 49),
downloaded once from physics.nist.gov into analysis/data/nist/ (HTML text output
of the NIST web programs, default energy grid).  The module doubles as the
range-energy library used by the Chapter 6-8 scripts.

Run:  python3 analysis/ch05_range_energy.py [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NIST = HERE / "data" / "nist"

# Physical constants (CODATA 2018)
ME_C2 = 0.51099895        # MeV, electron rest energy
MP_C2 = 938.27208816      # MeV, proton rest energy
MU_C2 = 931.49410242      # MeV, atomic mass unit
K_BETHE = 0.307075        # MeV cm^2/mol, 4 pi N_A r_e^2 m_e c^2
E_CHARGE = 1.602176634e-19
MEV_J = 1.602176634e-13
W_SI = 3.6                # eV per electron-hole pair in Si (ECSS-E-HB-10-12 eq. 15 uses 22.5 MeV/pC)
RHO_SI = 2.329            # g/cm^3 (NIST ESTAR/PSTAR silicon density)
RHO_AL_NIST = 2.699       # g/cm^3 (NIST)
RHO_AL_X1 = 2.70          # g/cm^3 used by EOSAT1_EXTENSIONS X-1

MAT = {"Al": "013", "Si": "014", "W": "074", "Pyrex": "169", "SiO2": "245",
       "PE": "221", "GaAs": "167", "Ta": "073"}
# Bethe inputs: Z/A and mean excitation energy I [eV] (ICRU 37/49 as used by NIST)
BETHE = {"Al": (13 / 26.9815, 166.0), "Si": (14 / 28.0855, 173.0)}


def _rows(path: Path):
    txt = path.read_text(encoding="utf-8", errors="replace").replace("<br>", "\n")
    out = []
    for line in txt.splitlines():
        parts = line.split()
        if len(parts) >= 5 and re.fullmatch(r"\d\.\d{3}E[+-]\d{2}", parts[0]):
            try:
                out.append([float(p) for p in parts])
            except ValueError:
                pass
    return np.array(out)


class Table:
    """One NIST table; columns depend on the program."""

    def __init__(self, prog: str, mat: str):
        self.prog, self.mat = prog, mat
        a = _rows(NIST / f"{prog}_{MAT[mat]}.html")
        if prog in ("pstar", "astar"):
            # T, S_e, S_n, S_tot, R_csda, R_proj, detour
            self.E, self.Se, self.Sn, self.S = a[:, 0], a[:, 1], a[:, 2], a[:, 3]
            self.R, self.Rp = a[:, 4], a[:, 5]
        else:
            # T, S_col, S_rad, S_tot, R_csda, rad yield, density effect
            self.E, self.Se, self.Srad, self.S = a[:, 0], a[:, 1], a[:, 2], a[:, 3]
            self.R, self.Y = a[:, 4], a[:, 5]
        self.lE, self.lR = np.log(self.E), np.log(self.R)

    def range(self, E):
        """CSDA range [g/cm^2] at energy E [MeV] (log-log interpolation)."""
        return np.exp(np.interp(np.log(E), self.lE, self.lR))

    def proj_range(self, E):
        return np.exp(np.interp(np.log(E), self.lE, np.log(self.Rp)))

    def energy(self, R):
        """Inverse of range(): energy [MeV] whose CSDA range is R [g/cm^2]."""
        return np.exp(np.interp(np.log(R), self.lR, self.lE))

    def stopping(self, E, kind="tot"):
        col = {"tot": self.S, "el": self.Se}[kind]
        return np.exp(np.interp(np.log(E), self.lE, np.log(col)))

    def residual(self, E, t):
        """Energy left after a path t [g/cm^2]; 0 if stopped."""
        E = np.asarray(E, float)
        R = self.range(E)
        out = np.zeros_like(E)
        m = R > t
        out[m] = self.energy(R[m] - t)
        return out


_cache: dict = {}


def table(prog: str, mat: str) -> Table:
    k = (prog, mat)
    if k not in _cache:
        _cache[k] = Table(prog, mat)
    return _cache[k]


def bethe_proton(E, mat="Al"):
    """Bethe electronic mass stopping power of a proton [MeV cm^2/g], no shell or
    density corrections (valid within a few per cent from ~5 MeV to ~1 GeV)."""
    ZA, I_eV = BETHE[mat]
    I = I_eV * 1e-6
    g = 1 + E / MP_C2
    b2 = 1 - 1 / g**2
    r = ME_C2 / MP_C2
    Tmax = 2 * ME_C2 * b2 * g**2 / (1 + 2 * g * r + r**2)
    arg = 2 * ME_C2 * b2 * g**2 * Tmax / I**2
    return K_BETHE * ZA / b2 * (0.5 * np.log(arg) - b2)


def let_si_mev_cm2_mg(E_p):
    """LET of a proton in Si [MeV cm^2/mg] from PSTAR electronic stopping."""
    return table("pstar", "Si").stopping(E_p, "el") / 1000.0


def let_to_charge_pc_per_um(let_mev_cm2_mg):
    """Charge deposited per micron of Si track [pC/um]."""
    dE_mev_per_um = let_mev_cm2_mg * 1000.0 * RHO_SI * 1e-4
    pairs = dE_mev_per_um * 1e6 / W_SI
    return pairs * E_CHARGE * 1e12


def fluence_to_dose_rad(phi_cm2, S_mev_cm2_g):
    """Dose [rad] = 1.602e-8 * fluence [cm^-2] * stopping power [MeV cm^2/g]."""
    return phi_cm2 * S_mev_cm2_g * MEV_J * 1000.0 / 1e-2  # J/kg -> rad (x100)


def bragg_curve(E0=50.0, mat="Al", n=4000):
    """Stopping power vs depth for a proton of initial energy E0 (CSDA)."""
    T = table("pstar", mat)
    R0 = float(T.range(E0))
    x = np.linspace(0, R0 * 0.9999, n)
    E = T.energy(R0 - x)
    return x, E, T.stopping(E)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(HERE / "ch05_range_energy.out.json"))
    args = ap.parse_args()
    pAl, pSi, eAl, eSi = (table("pstar", "Al"), table("pstar", "Si"),
                          table("estar", "Al"), table("estar", "Si"))
    aSi = table("astar", "Si")
    res: dict = {}

    # 5.1 Bethe vs PSTAR at 10 and 100 MeV (Al and Si)
    for m, T in (("Al", pAl), ("Si", pSi)):
        for E in (10.0, 100.0):
            b = float(bethe_proton(E, m))
            n = float(T.stopping(E, "el"))
            res[f"bethe_{m}_{int(E)}"] = {"bethe": b, "pstar_el": n, "diff_pct": 100 * (b - n) / n}

    # 5.2 Wall: 2.5 mm Al at 2.70 g/cm^3 [X-1]
    t_wall = 0.25 * RHO_AL_X1
    res["wall_areal_g_cm2"] = t_wall
    Ep_min = float(pAl.energy(t_wall))
    Ee_min = float(eAl.energy(t_wall))
    res["Ep_min_MeV"] = Ep_min
    res["Ee_min_MeV"] = Ee_min
    # route 2 for the proton threshold: integrate dE/dx = -S(E) numerically from Ep_min
    E, x = Ep_min, 0.0
    dx = t_wall / 20000
    while E > 0.01 and x < 2 * t_wall:
        E -= pAl.stopping(E) * dx
        x += dx
    res["Ep_min_integration_stop_depth_g_cm2"] = x
    # minimum energy for 1, 2.5, 5 mm
    res["Ep_min_by_mm"] = {mm: float(pAl.energy(mm / 10 * RHO_AL_X1)) for mm in (1.0, 2.5, 5.0)}
    res["Ee_min_by_mm"] = {mm: float(eAl.energy(mm / 10 * RHO_AL_X1)) for mm in (1.0, 2.5, 5.0)}
    # residual energy of a 50 MeV proton, two routes
    E50 = float(pAl.residual(np.array([50.0]), t_wall)[0])
    E, x = 50.0, 0.0
    n = 20000
    for _ in range(n):
        E -= pAl.stopping(E) * t_wall / n
    res["E50_residual_range"] = E50
    res["E50_residual_integration"] = E
    res["let_si_50MeV"] = float(let_si_mev_cm2_mg(50.0))
    res["let_si_residual"] = float(let_si_mev_cm2_mg(E50))
    res["let_si_peak_proton"] = float(np.max(pSi.Se) / 1000)
    res["let_si_peak_proton_E"] = float(pSi.E[np.argmax(pSi.Se)])
    res["let_si_peak_alpha"] = float(np.max(aSi.Se) / 1000)
    res["let_si_peak_alpha_E"] = float(aSi.E[np.argmax(aSi.Se)])
    # CSDA ranges at reference energies
    res["R_p_Al"] = {E: float(pAl.range(E)) for E in (10.0, 30.0, 50.0, 100.0)}
    res["R_e_Al"] = {E: float(eAl.range(E)) for E in (0.5, 1.0, 2.0, 5.0)}
    # projected/CSDA ratio at the threshold energy (ECSS-E-ST-10-12 6.2.3a.7)
    res["Rp_over_R_at_Epmin"] = float(pAl.proj_range(Ep_min) / pAl.range(Ep_min))
    res["Ep_min_projected"] = float(np.exp(np.interp(np.log(t_wall), np.log(pAl.Rp), pAl.lE)))

    # 5.3 LET <-> charge
    res["pC_per_um_per_LET1"] = let_to_charge_pc_per_um(1.0)
    res["pC_per_um_LET40"] = let_to_charge_pc_per_um(40.0)
    res["MeV_per_pC_check"] = 1.0 / (1e6 / W_SI * E_CHARGE * 1e12)   # should be 22.5 (ECSS-E-HB-10-12)

    # 5.4 dose of a fluence: 1e10 p/cm^2 at 50 MeV through Si
    res["dose_1e10_50MeV_rad"] = fluence_to_dose_rad(1e10, float(pSi.stopping(50.0)))
    res["dose_1e10_10MeV_rad"] = fluence_to_dose_rad(1e10, float(pSi.stopping(10.0)))
    # 1 g die, energy deposited
    res["energy_J_in_1g_for_dose"] = res["dose_1e10_50MeV_rad"] * 0.01 * 1e-3

    # 5.5 electron radiative fraction (radiation yield) and critical-energy ratio
    res["e_rad_yield_Al"] = {E: float(np.interp(np.log(E), eAl.lE, eAl.Y)) for E in (1.0, 2.0, 5.0)}
    res["e_rad_yield_W"] = {E: float(np.interp(np.log(E), table("estar", "W").lE, table("estar", "W").Y)) for E in (1.0, 2.0, 5.0)}
    eW = table("estar", "W")
    ratio_Al = eAl.Srad / eAl.Se
    ratio_W = eW.Srad / eW.Se
    res["E_crit_Al_MeV"] = float(np.exp(np.interp(0.0, np.log(ratio_Al), eAl.lE)))
    res["E_crit_W_MeV"] = float(np.exp(np.interp(0.0, np.log(ratio_W), eW.lE)))

    # 5.6 high-Z spot shield: same areal density 1.0 g/cm^2 in Al and W
    pW = table("pstar", "W")
    res["spot_1g"] = {
        "p_Al": float(pAl.energy(1.0)), "p_W": float(pW.energy(1.0)),
        "e_Al": float(eAl.energy(1.0)), "e_W": float(eW.energy(1.0)),
    }
    # Bragg-peak depth and peak/entry ratio for a 50 MeV proton in Al
    x, Eb, Sb = bragg_curve(50.0, "Al")
    res["bragg50"] = {"R0_g_cm2": float(x[-1]), "R0_mm": float(x[-1] / RHO_AL_NIST * 10),
                      "S_entry": float(Sb[0]), "S_peak_tab": float(Sb.max()),
                      "peak_over_entry": float(Sb.max() / Sb[0])}
    # Geometric nuclear-interaction estimate (sigma = pi r0^2 A^(2/3), r0 = 1.2 fm)
    A = 26.98
    sig = math.pi * (1.2e-13) ** 2 * A ** (2 / 3)
    n_atoms = 6.02214076e23 / A
    lam = 1 / (sig * n_atoms)
    res["nuclear_mfp_Al_g_cm2"] = lam
    res["P_nuc_in_range_100MeV"] = 1 - math.exp(-float(pAl.range(100.0)) / lam)
    res["P_nuc_in_wall"] = 1 - math.exp(-t_wall / lam)

    # Problems
    res["prob_residual"] = {E: {"E_res": float(pAl.residual(np.array([E]), t_wall)[0]),
                                "LET_res": float(let_si_mev_cm2_mg(pAl.residual(np.array([E]), t_wall)[0]))}
                            for E in (30.0, 100.0)}
    Path(args.json).write_text(json.dumps(res, indent=1, default=float))
    for k, v in res.items():
        print(k, v)


if __name__ == "__main__":
    main()
