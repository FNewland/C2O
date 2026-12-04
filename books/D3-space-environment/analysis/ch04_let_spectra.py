"""D3 Chapter 4: LET in silicon of protons, alphas and heavy ions; LET-to-charge conversion.

Inputs: NIST PSTAR and ASTAR electronic stopping powers for silicon (cached tables
analysis/data/nist/pstar_014.html, astar_014.html) [NIST-STAR]. Heavy ions by Z^2 scaling of the
proton stopping power at the same speed (fully stripped ions; valid above a few MeV/nucleon).
Si density 2.329 g/cm^3; 3.6 eV per electron-hole pair [ASSUMPTION, standard value].

Run: python3 analysis/ch04_let_spectra.py -> analysis/ch04_let_spectra.out.json
"""
from __future__ import annotations

import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ch01_04_common import HERE, load_nist, write_json  # noqa: E402

RHO_SI = 2.329
M_U_MEV = 931.494


def zeff(Z, Eu):
    """Barkas effective charge Z[1 - exp(-125 beta Z^(-2/3))] [ASSUMPTION: standard approximation]."""
    g = 1 + np.asarray(Eu, float) / M_U_MEV
    beta = np.sqrt(1 - 1 / g ** 2)
    return Z * (1 - np.exp(-125 * beta * Z ** (-2.0 / 3.0)))
W_PAIR_EV = 3.6
Q_E = 1.602176634e-19
M_P_U = 1.00728     # proton mass in u
M_A_U = 4.00151     # alpha mass in u


def main():
    p = load_nist("pstar_014"); a = load_nist("astar_014")
    Ep, Sp = p[:, 0], p[:, 1] / 1000.0          # MeV, MeV cm2/mg (electronic)
    Ea, Sa = a[:, 0], a[:, 1] / 1000.0
    R = {}
    i = int(np.argmax(Sp)); R["p_LET_max"] = float(Sp[i]); R["p_E_at_max_MeV"] = float(Ep[i])
    j = int(np.argmin(Sp)); R["p_LET_min"] = float(Sp[j]); R["p_E_at_min_MeV"] = float(Ep[j])
    for E in (1, 10, 30, 100, 1000):
        R[f"p_LET_{E}MeV"] = float(np.interp(E, Ep, Sp))
    i = int(np.argmax(Sa)); R["a_LET_max"] = float(Sa[i]); R["a_E_at_max_MeV"] = float(Ea[i])
    # pC/um conversion
    pairs_per_pC = 1e-12 / Q_E
    mev_per_um = pairs_per_pC * W_PAIR_EV / 1e6
    mg_cm2_per_um = RHO_SI * 1e-4 * 1000
    R["LET_per_pC_um"] = mev_per_um / mg_cm2_per_um
    # Z^2 scaling check against ASTAR: alpha at 100 MeV/u (Ea = 400.6 MeV) vs proton at 100 MeV/u
    Eu = 100.0
    Sp_u = np.interp(Eu * M_P_U, Ep, Sp)
    Sa_u = np.interp(Eu * M_A_U, Ea, Sa)
    R["check_alpha_over_proton_same_speed_100MeVu"] = float(Sa_u / Sp_u)
    Sp_u10 = np.interp(10 * M_P_U, Ep, Sp); Sa_u10 = np.interp(10 * M_A_U, Ea, Sa)
    R["check_alpha_over_proton_same_speed_10MeVu"] = float(Sa_u10 / Sp_u10)
    # heavy ions by Z^2 scaling at same E/u
    ions = {"C": 6, "O": 8, "Si": 14, "Fe": 26}
    for name, Z in ions.items():
        for Eu in (10, 100, 1000):
            R[f"{name}_LET_{Eu}MeVu"] = float(Z ** 2 * np.interp(Eu * M_P_U, Ep, Sp))
    R["Fe_LET_min"] = float(26 ** 2 * Sp.min())
    for Eu in (1, 3, 10, 100):
        R[f"Fe_LET_Zeff_{Eu}MeVu"] = float(zeff(26, Eu) ** 2 * np.interp(Eu * M_P_U, Ep, Sp))
        R[f"Fe_Zeff_{Eu}MeVu"] = float(zeff(26, Eu))
    Eg = np.geomspace(0.2, 1000, 2000)
    R["Fe_LET_Zeff_peak"] = float(np.max(zeff(26, Eg) ** 2 * np.interp(Eg * M_P_U, Ep, Sp)))
    R["Fe_E_at_Zeff_peak_MeVu"] = float(Eg[np.argmax(zeff(26, Eg) ** 2 * np.interp(Eg * M_P_U, Ep, Sp))])
    R["Fe_charge_fC_um_Zeff_10MeVu"] = 1000 * R["Fe_LET_Zeff_10MeVu"] / R["LET_per_pC_um"]
    R["O_LET_Zeff_peak"] = float(np.max(zeff(8, Eg) ** 2 * np.interp(Eg * M_P_U, Ep, Sp)))
    R["charge_fC_per_um"] = {k: 1000 * R[k] / R["LET_per_pC_um"] for k in
                             ("p_LET_max", "p_LET_10MeV", "p_LET_100MeV", "a_LET_max",
                              "Fe_LET_10MeVu", "Fe_LET_1000MeVu")}
    np.savez(HERE / "ch04_let.npz", Ep=Ep, Sp=Sp, Ea=Ea, Sa=Sa)
    write_json(R, HERE / "ch04_let_spectra.out.json")
    for k, v in R.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------------------------------------
# Worst-day and worst-5-minute solar-ion LET flux behind 1 g/cm2 Al (ECSS-E-ST-10-04 9.3b.4 default)
# for the six species tabulated in ECSS-E-ST-10-04 Tables B-10/B-11 (H, He, C, N, O, Fe), fully
# ionised (9.2.2.3b), with EOSAT-1 orbit-averaged geomagnetic transmission (Pc = 16/L^2, from
# analysis/ch04_transmission.npz) and the Earth-shadow factor; at the poles T = 1.
# Ion transport by range scaling R_ion(E/u) = (A/Z^2) R_p(E/u) with PSTAR CSDA ranges in Al;
# LET in Si at the exit energy: PSTAR (H), ASTAR (He), and for C, N, O, Fe Zeff^2 x proton
# electronic stopping at the same speed (Barkas effective charge, see zeff()).
SPECIES = {"H": (1, 1.008), "He": (2, 4.0026), "C": (6, 12.011), "N": (7, 14.007), "O": (8, 15.999),
           "Fe": (26, 55.845)}
M_U = 931.494


def ion_let_flux(table_key, shield_gcm2=1.0, polar=False):
    import json, math
    tb = json.loads((HERE / "data" / "ch04_ecss_tables_B10_B12.json").read_text())
    rows = np.array(tb[table_key]); Eu = rows[:, 0]; m = Eu <= 1000; Eu = Eu[m]
    tr = np.load(HERE / "ch04_transmission.npz")
    sh = json.loads((HERE / "ch04_cutoff_transmission.out.json").read_text())["shadow_factor"]
    pal = load_nist("pstar_013"); Ep_al, Rp_al = pal[:, 0], pal[:, 4]
    psi = load_nist("pstar_014"); Ep_si, Sp_si = psi[:, 0], psi[:, 1] / 1000.0
    asi = load_nist("astar_014"); Ea_si, Sa_si = asi[:, 0], asi[:, 1] / 1000.0
    Rp = lambda e: np.exp(np.interp(np.log(e), np.log(Ep_al), np.log(Rp_al)))
    Ep = lambda r: np.exp(np.interp(np.log(r), np.log(Rp_al), np.log(Ep_al)))
    Eg = np.geomspace(1.0, 1000.0, 40000)
    let_all, w_all = [], []
    for k, (name, (Z, A)) in enumerate(SPECIES.items()):
        f = rows[m, 1 + k] * 1e-4 * 4 * math.pi        # cm^-2 s^-1 (MeV/u)^-1, omnidirectional
        fg = np.exp(np.interp(np.log(Eg), np.log(Eu), np.log(np.maximum(f, 1e-300))))
        R_gv = (A / Z) * np.sqrt(Eg ** 2 + 2 * M_U * Eg) / 1000.0
        T = np.ones_like(Eg) if polar else np.interp(R_gv, tr["R"], tr["T_eosat"], left=tr["T_eosat"][0], right=1.0) * sh
        if polar:
            T = T * sh
        r_left = Rp(Eg) - shield_gcm2 * Z ** 2 / A
        ok = r_left > Rp(Ep_al[0]) * 1.01
        Eexit = np.where(ok, Ep(np.maximum(r_left, Rp(Ep_al[0]) * 1.01)), 0.0)
        if Z == 1:      # NIST PSTAR already includes the low-energy charge state
            let = np.where(ok, np.interp(Eexit * M_P_U, Ep_si, Sp_si), 0.0)
        elif Z == 2:    # NIST ASTAR
            let = np.where(ok, np.interp(Eexit * M_A_U, Ea_si, Sa_si), 0.0)
        else:
            let = np.where(ok, zeff(Z, Eexit) ** 2 * np.interp(Eexit * M_P_U, Ep_si, Sp_si), 0.0)
        dE = np.gradient(Eg)
        let_all.append(let[ok]); w_all.append((fg * T * dE)[ok])
    let_all = np.concatenate(let_all); w_all = np.concatenate(w_all)
    o = np.argsort(let_all)[::-1]
    cumflux = np.cumsum(w_all[o])
    return let_all[o], cumflux       # integral flux > LET (cm^-2 s^-1)


def let_integral_at(let_sorted_desc, cum, L):
    i = np.searchsorted(-let_sorted_desc, -L, side="right")
    return float(cum[i - 1]) if i > 0 else 0.0


def ion_section(R):
    for key, lab in (("B11_worst_day", "worstday"), ("B10_worst5min", "worst5min")):
        for polar in (False, True):
            Ls, cum = ion_let_flux(key, 1.0, polar)
            tag = f"{lab}_{'polar' if polar else 'orbitavg'}"
            R[tag] = {f"gt{L}": let_integral_at(Ls, cum, L) for L in (0.1, 1, 3, 10, 20, 30)}
            R[tag]["LET_max"] = float(Ls.max())
            np.savez(HERE / f"ch04_letflux_{tag}.npz", LET=Ls, cum=cum)
    # per day for worst day
    R["worstday_orbitavg_per_day_gt10"] = R["worstday_orbitavg"]["gt10"] * 86400
    R["worstday_polar_per_day_gt10"] = R["worstday_polar"]["gt10"] * 86400


if __name__ == "__main__":
    import json
    R = json.loads((HERE / "ch04_let_spectra.out.json").read_text())
    ion_section(R)
    write_json(R, HERE / "ch04_let_spectra.out.json")
    for k in ("worstday_orbitavg", "worstday_polar", "worst5min_orbitavg", "worst5min_polar",
              "worstday_orbitavg_per_day_gt10", "worstday_polar_per_day_gt10"):
        print(k, R[k])
