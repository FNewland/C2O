"""D3 Chapter 4: geomagnetic cutoff, orbit transmission, solar-proton mission fluence (ESP model of
ECSS-E-ST-10-04 Annex B.6, with a JPL-type Monte Carlo as a second statistical route) and GCR
proton spectra (force field) for EOSAT-1.

ECSS-E-ST-10-04C Rev.1 items used (free PDF, ecss.nl, read 2026-12-01): 9.2.2.2 (ESP for
missions of 1 yr or more), Annex B.1 and eq. B-1 (solar maximum year 2013.5 + 11(i - 24); high
activity from 2.5 yr before to 4.5 yr after), Table B-8/B-9 (ESP parameters), Table I-4 (ESP
benchmark), 9.2.4 and eq. B-14 (vertical cutoff Pc = 16/L^2 GV), eq. B-15 (storm lowering
dPc/Pc = 0.54 exp(-Pc/2.9)), Table B-11 (CREME-96 worst-day proton spectrum, for the S3 shape).

Inputs
  orbit.yaml TLE (SGP4, 7 d at 60 s); IGRF-14 degree-1 terms (ppigrf) for the Stormer constant;
  McIlwain L from IRBEM (IGRF, no external field).
  JPL-type solar proton model parameters as given on the SPENVIS background page [SPENVIS]:
    >10 MeV log10(mu) 8.07, log10(sigma) 1.10, w 6.15 events per active year;
    >30 MeV 7.42, 1.2, 5.40 (Rosenqvist et al. updates); active period peak-2.5 to peak+4.5 yr;
    recommended confidence 95 % for 2- and 3-year missions (Tranquille and Daly 1992, as listed).
    King (1974) anomalously-large event J(>E) = 7.9e9 exp((30-E)/26.5) cm^-2; ESP worst case
    >30 MeV event 1.32e10 cm^-2; proton rigidity R = sqrt(E^2 + 1862 E)/1000 GV.
  Proton LIS, Corti et al. (2016) Eq. 5, force-field fit parameters (Table 1); phi = 282.7 MV
  (PAMELA, Dec 2009) and 600 MV (AMS-02 average) [CORTI2016].
  Solar cycle 25 peak 2024.79 (smoothed SN, analysis/ch01_activity_cases.out.json).
  NIST PSTAR CSDA range of protons in aluminium (analysis/data/nist/pstar_013.html) [NIST-STAR].

Run: python3 analysis/ch04_cutoff_transmission.py -> analysis/ch04_cutoff_transmission.out.json
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ch01_04_common import (HERE, RE, RE_IGRF, C_LIGHT, M_P_MEV, YEAR_S, track,  # noqa: E402
                            circular_track, dipole_params, irbem_Lm_B, load_nist, write_json)

EPOCH = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
ECSS_C = 16.0          # GV, ECSS-E-ST-10-04 eq. B-14
ESP_T = {1: (8.877e10, 0.940), 3: (3.297e10, 3.038), 5: (1.973e10, 5.250),
         7: (1.371e10, 7.575), 10: (9.089e9, 11.239), 15: (5.476e9, 17.675),
         20: (3.707e9, 24.351), 25: (2.687e9, 31.126), 30: (2.034e9, 37.889),
         35: (1.589e9, 44.572), 40: (1.273e9, 51.130), 45: (1.038e9, 57.504),
         50: (8.602e8, 63.674), 55: (7.215e8, 69.642), 60: (6.117e8, 75.368),
         70: (4.518e8, 86.122), 80: (3.431e8, 95.852), 90: (2.665e8, 104.635),
         100: (2.109e8, 112.465)}                       # Table B-8
ESP_HI = {125: 0.603, 150: 0.390, 175: 0.267, 200: 0.191, 225: 0.141, 250: 0.107,
          275: 0.0823, 300: 0.0647}                    # Table B-9
ESP_I4 = {(10, 90, 1): 1.97e10, (10, 90, 2): 4.11e10, (10, 95, 2): 6.78e10, (10, 95, 3): 9.75e10,
          (30, 95, 2): 1.57e10, (100, 95, 2): 1.53e9, (1, 50, 1): 6.37e10, (100, 99, 3): 8.69e9}
JPL = {10: (8.07, 1.10, 6.15), 30: (7.42, 1.20, 5.40)}
KING_AL = (7.9e9, 26.5)
ESP_MAX30 = 1.32e10
CORTI = dict(N=11740.0, mu=-0.559, sigma=0.563, nu=0.4315, g1=-2.4482, Rb1=6.2, dg1=-0.4227,
             s1=-0.108, Rb2=545.0, dg2=-0.6, s2=-0.4)
MP_GEV = M_P_MEV / 1000.0
AL_RHO = 2.70           # g/cm^3
WALL_GCM2 = 0.675       # 2.5 mm Al [X-1]
SKIN_M2 = 0.284         # 6U envelope area (EOSAT1_EXTENSIONS X-1 consistency check)
SEED = 20261201


def esp(E, T, cl):
    """ESP fluence (cm^-2) of protons > E MeV not exceeded with probability cl in T active years."""
    from statistics import NormalDist
    if E > 100:
        return ESP_HI[E] * esp(100, T, cl)
    mean, rv = ESP_T[E]
    s2 = math.log(1 + rv / T)
    mu = math.log(T * mean) - s2 / 2
    return math.exp(mu + math.sqrt(s2) * NormalDist().inv_cdf(cl))


def esp_spectrum(T, cl):
    Es = np.array(sorted(list(ESP_T) + list(ESP_HI)), float)
    Js = np.array([esp(int(E), T, cl) for E in Es])
    def J(E):
        E = np.asarray(E, float)
        out = np.exp(np.interp(np.log(E), np.log(Es), np.log(Js)))
        # above 300 MeV: extrapolate the last log-log slope
        k = math.log(Js[-1] / Js[-2]) / math.log(Es[-1] / Es[-2])
        return np.where(E > Es[-1], Js[-1] * (E / Es[-1]) ** k, out)
    return J, Es, Js


def stormer_C(date):
    dp = dipole_params(date)
    return dp["B0_T"] * RE_IGRF * 1e3 * C_LIGHT / 4.0 / 1e9, dp     # GV


def R_of_E(E_mev):
    """Proton rigidity (GV) from kinetic energy (MeV): SPENVIS form sqrt(E^2+1862E)/1000."""
    return np.sqrt(E_mev ** 2 + 2 * M_P_MEV * E_mev) / 1000.0


def E_of_R(R_gv):
    return (np.sqrt(R_gv ** 2 + MP_GEV ** 2) - MP_GEV) * 1000.0


def transmission(Rc, R_grid):
    """Fraction of samples with vertical cutoff below each rigidity."""
    Rs = np.sort(Rc)
    return np.searchsorted(Rs, R_grid, side="right") / len(Rs)


def shadow_factor(r_km):
    """Visible (non-Earth) solid-angle fraction for an isotropic flux at radius r."""
    rho = math.asin((RE + 0.0) / r_km)
    return (1 + math.cos(rho)) / 2


def jpl_mc(T_active, n=200000, seed=SEED):
    rng = np.random.default_rng(seed)
    out = {}
    for E, (lmu, lsig, w) in JPL.items():
        N = rng.poisson(w * T_active, n)
        tot = np.zeros(n)
        idx = np.repeat(np.arange(n), N)
        F = 10 ** rng.normal(lmu, lsig, N.sum())
        np.add.at(tot, idx, F)
        pct = {str(p): float(np.percentile(tot, p)) for p in (50, 75, 90, 95, 97, 99)}
        # second route: largest-event approximation P(S <= x) ~ exp(-w T Q(x)), Q = lognormal
        # exceedance (the form of the ESP worst-case distribution); a lower bound on the sum
        from statistics import NormalDist
        big = {}
        for p in (90, 95, 97):
            q = -math.log(p / 100) / (w * T_active)
            z = NormalDist().inv_cdf(1 - q)
            big[str(p)] = 10 ** (lmu + z * lsig)
        out[E] = {"pct": pct, "largest_event_quantile": big,
                  "mean_events": w * T_active,
                  "p_zero_events": float(np.mean(N == 0)), "p_zero_analytic": math.exp(-w * T_active)}
    return out


def exp_spectrum(J10, J30):
    E0 = 20.0 / math.log(J10 / J30)
    return lambda E: J10 * np.exp(-(np.asarray(E) - 10.0) / E0), E0


def transmitted_integral(Jint, Tfun, Emin, Emax=2000.0, n=4000, shadow=1.0):
    E = np.geomspace(Emin, Emax, n)
    J = Jint(E)
    dJ = -np.gradient(J, E)
    T = Tfun(R_of_E(E))
    return float(shadow * np.trapezoid(T * dJ, E) + shadow * Jint(Emax) * Tfun(R_of_E(Emax)))


def corti_lis_R(R):
    c = CORTI
    sig = (1 + np.exp(-(np.log(R) - c["mu"]) / c["sigma"])) ** (-1 / c["nu"])
    brk = (1 + ((R / c["Rb1"]) * (1 + (R / c["Rb2"]) ** (c["dg2"] / c["s2"])) ** c["s2"]) ** (
        c["dg1"] / c["s1"])) ** c["s1"]
    return c["N"] * sig * R ** c["g1"] * brk          # m^-2 sr^-1 s^-1 GV^-1


def lis_T(Tgev):
    """Proton LIS per unit kinetic energy (m^-2 sr^-1 s^-1 GeV^-1)."""
    R = np.sqrt(Tgev ** 2 + 2 * MP_GEV * Tgev)
    dRdT = (Tgev + MP_GEV) / R
    return corti_lis_R(R) * dRdT


def force_field_T(Tgev, phi_mv):
    Phi = phi_mv / 1000.0     # GeV for Z = 1
    return Tgev * (Tgev + 2 * MP_GEV) / ((Tgev + Phi) * (Tgev + Phi + 2 * MP_GEV)) * lis_T(Tgev + Phi)


def main():
    R = {}
    C26, dp = stormer_C(EPOCH)
    C55, _ = stormer_C(datetime(1955, 1, 1, tzinfo=timezone.utc))
    R["stormer_C_2026_GV"], R["stormer_C_1955_GV"] = C26, C55
    R["dipole_M_2026"] = dp["M_Am2"]

    tr = track(24 * 7, 60.0)
    L, _, _ = irbem_Lm_B(tr["t"], tr["lat"], tr["lon"], tr["h"])
    L = np.where(np.isfinite(L), L, 1e3)
    Rc = ECSS_C / L ** 2                     # baseline, ECSS eq. B-14
    Rc_th = C26 / L ** 2                     # pure dipole Stormer constant (2026 moment)
    rmean = float(tr["rmag"].mean())
    R["shadow_factor"] = shadow_factor(rmean)
    R["shadow_rho_deg"] = math.degrees(math.asin(RE / rmean))
    R["storm_dPc_frac_at_1GV"] = 0.54 * math.exp(-1 / 2.9)
    R["storm_dPc_frac_at_10GV"] = 0.54 * math.exp(-10 / 2.9)
    R["Rc_track_max"], R["Rc_track_median"] = float(Rc.max()), float(np.median(Rc))
    R["pct_time_Rc_lt_0p5GV"] = float(100 * np.mean(Rc < 0.5))
    R["pct_time_Rc_lt_1GV"] = float(100 * np.mean(Rc < 1.0))
    R["pct_time_inv_lat_gt60"] = float(100 * np.mean(L > 4))
    R["Rc_at_L4"] = ECSS_C / 16
    R["E_at_Rc_L4_MeV"] = float(E_of_R(ECSS_C / 16))
    R["Rc_at_L5"] = ECSS_C / 25
    R["E_at_Rc_L5_MeV"] = float(E_of_R(ECSS_C / 25))
    R["Rc_at_L10"] = ECSS_C / 100
    R["E_at_Rc_L10_MeV"] = float(E_of_R(ECSS_C / 100))
    R["pct_time_L_gt5"] = float(100 * np.mean(L > 5))

    # 51.6 deg comparison orbit at the same altitude
    c = circular_track(513.0, 51.6, days=7, step_s=60)
    Li, _, _ = irbem_Lm_B(c["t"], c["lat"], c["lon"], c["h"])
    Li = np.where(np.isfinite(Li), Li, 1e3)
    Rci = ECSS_C / Li ** 2
    R["iss_Rc_min"] = float(Rci.min())
    R["iss_pct_time_Rc_lt_1GV"] = float(100 * np.mean(Rci < 1.0))
    R["iss_E_at_Rc_min_MeV"] = float(E_of_R(Rci.min()))

    Rg = np.geomspace(0.05, 20, 400)
    Te, Ti = transmission(Rc, Rg), transmission(Rci, Rg)
    Tth = transmission(Rc_th, Rg)
    Tfth = lambda r: np.interp(r, Rg, Tth, left=Tth[0], right=1.0)
    np.savez(HERE / "ch04_transmission.npz", R=Rg, T_eosat=Te, T_iss=Ti, E=E_of_R(Rg))
    Tfe = lambda r: np.interp(r, Rg, Te, left=Te[0], right=1.0)
    Tfi = lambda r: np.interp(r, Rg, Ti, left=Ti[0], right=1.0)
    for E in (10, 30, 100, 1000):
        R[f"T_eosat_{E}MeV"] = float(Tfe(R_of_E(E)))
        R[f"T_iss_{E}MeV"] = float(Tfi(R_of_E(E)))
    R["T_eosat_R20GV"] = float(Tfe(20.0))
    R["R_10MeV_GV"] = float(R_of_E(10.0)); R["R_100MeV_GV"] = float(R_of_E(100.0))

    # storm: ECSS eq. B-15, and (problem 4.3) cutoffs lowered by 1 GV
    Rc_storm = Rc * (1 - 0.54 * np.exp(-Rc / 2.9))
    Ts = transmission(Rc_storm, Rg)
    Tfs = lambda r: np.interp(r, Rg, Ts, left=Ts[0], right=1.0)
    Ts1 = transmission(np.maximum(Rc - 1.0, 0.0), Rg)
    Tfs1 = lambda r: np.interp(r, Rg, Ts1, left=Ts1[0], right=1.0)
    for E in (10, 30, 100):
        R[f"T_storm_{E}MeV"] = float(Tfs(R_of_E(E)))
    np.savez(HERE / "ch04_transmission.npz", R=Rg, T_eosat=Te, T_iss=Ti, T_storm=Ts, T_dipole14=Tth,
             E=E_of_R(Rg))

    # --- solar protons: active years and Monte Carlo
    cyc = json.loads((HERE / "ch01_activity_cases.out.json").read_text())
    ymax = 2013.5 + 11 * (25 - 24)          # ECSS eq. B-1
    act0, act1 = ymax - 2.5, ymax + 4.5
    R["ecss_c25_max_year"] = ymax
    R["observed_c25_max_year"] = cyc["cycles"][-1]["max_year"]
    t0 = 2026.64
    R["active_period"] = [act0, act1]
    R["mission_start_decyr"] = t0
    R["active_years_2yr"] = max(0.0, min(t0 + 2, act1) - max(t0, act0))
    R["active_years_3yr"] = max(0.0, min(t0 + 3, act1) - max(t0, act0))
    R["active_years_3yr_observed_peak"] = max(0.0, min(t0 + 3, cyc["c25_active_end"]) - max(t0, cyc["c25_active_start"]))
    # ESP (baseline) at the confidence levels used in the chapter
    espR = {}
    for lab, T in (("2yr", R["active_years_2yr"]), ("3yr", R["active_years_3yr"])):
        for cl in (0.5, 0.9, 0.95, 0.97, 0.99):
            espR[f"{lab}_{int(cl*100)}"] = {str(E): esp(E, T, cl) for E in (1, 10, 30, 50, 100, 200, 300)}
    R["esp"] = espR
    R["esp_benchmark_I4"] = {str(k): {"computed": esp(k[0], k[2], k[1] / 100), "table_I4": v}
                             for k, v in ESP_I4.items()}
    R["esp_benchmark_max_rel_err"] = max(abs(esp(k[0], k[2], k[1] / 100) / v - 1) for k, v in ESP_I4.items())
    mc2 = jpl_mc(R["active_years_2yr"])
    mc2b = jpl_mc(R["active_years_2yr"], n=400000, seed=SEED + 1)
    R["check_mc_seed_95_gt10_ratio"] = mc2b[10]["pct"]["95"] / mc2[10]["pct"]["95"]
    R["check_mc_seed_95_gt30_ratio"] = mc2b[30]["pct"]["95"] / mc2[30]["pct"]["95"]
    mc3 = jpl_mc(R["active_years_3yr"])
    R["jpl_2yr"] = {str(k): v for k, v in mc2.items()}
    R["jpl_3yr"] = {str(k): v for k, v in mc3.items()}
    R["king_AL_gt10"] = KING_AL[0] * math.exp(20 / KING_AL[1])
    R["king_AL_gt30"] = KING_AL[0]
    R["esp_worst_event_gt30"] = ESP_MAX30
    tr3 = json.loads((HERE / "ch03_trapped_spectra.out.json").read_text())
    R["trapped_p10_per_year"] = tr3["AP8MIN_avg_int"]["10"] * YEAR_S

    sh = R["shadow_factor"]
    spectra = {}
    for lab, T in (("2yr", R["active_years_2yr"]), ("3yr", R["active_years_3yr"])):
        for cl in (0.9, 0.95, 0.97):
            spectra[f"{lab}_{int(cl*100)}"] = (esp_spectrum(T, cl)[0], None)
    for cl in ("90", "95"):
        J, E0 = exp_spectrum(mc2[10]["pct"][cl], mc2[30]["pct"][cl])
        spectra[f"jpl2yr_{cl}"] = (J, E0)
    king = lambda E: KING_AL[0] * np.exp((30 - np.asarray(E)) / KING_AL[1])
    spectra["king_AL"] = (king, KING_AL[1])
    trans = {}
    for k, (J, E0) in spectra.items():
        d = {"E0_MeV": E0}
        for E in (10, 30, 50, 100):
            d[f"free_gt{E}"] = float(J(E))
            d[f"trans_gt{E}"] = transmitted_integral(J, Tfe, E, shadow=sh)
            d[f"iss_trans_gt{E}"] = transmitted_integral(J, Tfi, E, shadow=sh)
        d["storm_trans_gt10"] = transmitted_integral(J, Tfs, 10, shadow=sh)
        d["storm1GV_trans_gt10"] = transmitted_integral(J, Tfs1, 10, shadow=sh)
        d["dipole14_trans_gt10"] = transmitted_integral(J, Tfth, 10, shadow=sh)
        d["eff_T_gt10"] = d["trans_gt10"] / d["free_gt10"]
        d["eff_T_gt100"] = d["trans_gt100"] / d["free_gt100"]
        trans[k] = d
    R["sep_transmitted"] = trans
    R["king_AL_trans_gt10_over_trapped_year"] = trans["king_AL"]["trans_gt10"] / R["trapped_p10_per_year"]
    R["storm_increase_gt10_pct_2yr95"] = 100 * (trans["2yr_95"]["storm_trans_gt10"] /
                                                trans["2yr_95"]["trans_gt10"] - 1)
    R["storm1GV_increase_gt10_pct_2yr95"] = 100 * (trans["2yr_95"]["storm1GV_trans_gt10"] /
                                                   trans["2yr_95"]["trans_gt10"] - 1)
    R["dipole14_vs_ecss16_gt10_pct"] = 100 * (trans["2yr_95"]["dipole14_trans_gt10"] /
                                              trans["2yr_95"]["trans_gt10"] - 1)
    R["jpl_over_esp_2yr95_gt10"] = trans["jpl2yr_95"]["free_gt10"] / trans["2yr_95"]["free_gt10"]
    R["jpl_over_esp_2yr95_gt30"] = trans["jpl2yr_95"]["free_gt30"] / trans["2yr_95"]["free_gt30"]
    # check: spectrum shape ratio vs MC ratio at 50 MeV against King ordinary shape (info)
    king_ord = lambda E: 8.38e7 * (np.exp(-np.asarray(E) / 20.2) + 45.6 * np.exp(-np.asarray(E) / 3))
    R["king_ordinary_ratio_30_10"] = float(king_ord(30) / king_ord(10))
    R["mc2_95_ratio_30_10"] = mc2[30]["pct"]["95"] / mc2[10]["pct"]["95"]
    R["esp2_95_ratio_30_10"] = R["esp"]["2yr_95"]["30"] / R["esp"]["2yr_95"]["10"]
    # limiting check: polar (T=1) => transmitted = shadow * free
    one = lambda r: np.ones_like(np.asarray(r, float))
    R["check_polar_limit"] = transmitted_integral(spectra["2yr_95"][0], one, 10, shadow=1.0) / float(
        spectra["2yr_95"][0](10))

    # --- shielding needed to make the 95 % fluence equal to the 90 % fluence behind 2.5 mm
    pst = load_nist("pstar_013")
    Etab, Rtab = pst[:, 0], pst[:, 4]
    E_of_t = lambda t: float(np.exp(np.interp(np.log(t), np.log(Rtab), np.log(Etab))))
    J90 = spectra["2yr_90"][0]; J95 = spectra["2yr_95"][0]   # ESP
    Ew = E_of_t(WALL_GCM2)
    target = transmitted_integral(J90, Tfe, Ew, shadow=sh)
    lo, hi = WALL_GCM2, 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if transmitted_integral(J95, Tfe, E_of_t(mid), shadow=sh) > target:
            lo = mid
        else:
            hi = mid
    R["E_min_penetrate_2p5mm_MeV"] = Ew
    R["fluence90_behind_2p5mm"] = target
    R["fluence95_behind_2p5mm"] = transmitted_integral(J95, Tfe, Ew, shadow=sh)
    R["t95_equiv_gcm2"] = hi
    R["t95_equiv_mm"] = hi / AL_RHO * 10
    R["delta_mass_6U_skin_kg"] = (hi - WALL_GCM2) * 10 * SKIN_M2        # g/cm2 -> kg/m2 x m2

    # --- S3 event (>=10 MeV flux 1e3 pfu), King AL spectral shape [assumption]
    pfu = 1e3
    omni = 4 * math.pi * pfu
    tb = json.loads((HERE / "data" / "ch04_ecss_tables_B10_B12.json").read_text())
    rows = np.array(tb["B11_worst_day"])
    Ed, fd = rows[:, 0], rows[:, 1]                 # MeV, m^-2 s^-1 sr^-1 MeV^-1 (protons)
    m_ = Ed <= 1000
    Ed, fd = Ed[m_], fd[m_]
    cum = np.array([np.trapezoid(fd[i:], Ed[i:]) for i in range(len(Ed))])     # >E, per m2 s sr
    norm = omni / float(np.exp(np.interp(math.log(10), np.log(Ed), np.log(np.maximum(cum, 1e-30)))))
    shapeJ = lambda E: norm * np.exp(np.interp(np.log(np.asarray(E, float)), np.log(Ed), np.log(np.maximum(cum, 1e-30))))
    R["worstday_B11_gt10_pfu"] = float(np.exp(np.interp(math.log(10), np.log(Ed), np.log(np.maximum(cum, 1e-30))))) * 1e-4
    R["S3_omni_free_gt10"] = omni
    R["S3_orbit_avg_trans_gt10"] = transmitted_integral(shapeJ, Tfe, 10, shadow=sh)
    R["S3_polar_gt10"] = omni * sh
    R["S3_iss_avg_trans_gt10"] = transmitted_integral(shapeJ, Tfi, 10, shadow=sh)

    # --- GCR protons, force field
    Tg = np.geomspace(1e-2, 1e3, 3000)          # GeV
    gcr = {}
    for phi in (0.0, 282.7, 600.0):
        f = force_field_T(Tg, phi)               # m^-2 sr^-1 s^-1 GeV^-1
        Rr = np.sqrt(Tg ** 2 + 2 * MP_GEV * Tg)
        jint = lambda Emin: float(np.trapezoid(f[Tg >= Emin], Tg[Tg >= Emin]))
        free = 4 * math.pi * jint(0.01) * 1e-4                       # cm^-2 s^-1
        trans = 4 * math.pi * float(np.trapezoid(f * Tfe(Rr), Tg)) * 1e-4 * sh
        trans_i = 4 * math.pi * float(np.trapezoid(f * Tfi(Rr), Tg)) * 1e-4 * sh
        gcr[str(phi)] = {"omni_free_gt10MeV_cm2s": free, "orbit_avg_trans_cm2s": trans,
                         "iss_avg_trans_cm2s": trans_i, "eff_T": trans / free,
                         "peak_T_GeV": float(Tg[np.argmax(f)]),
                         "flux_1GeV": float(np.interp(1.0, Tg, f))}
        np.savez(HERE / f"ch04_gcr_phi{int(phi)}.npz", T=Tg, f=f)
    R["gcr"] = gcr
    two = 2 * YEAR_S
    R["gcr_2yr_fluence_free_phi283"] = gcr["282.7"]["omni_free_gt10MeV_cm2s"] * two
    R["gcr_2yr_fluence_trans_phi283"] = gcr["282.7"]["orbit_avg_trans_cm2s"] * two
    R["gcr_2yr_fluence_trans_phi600"] = gcr["600.0"]["orbit_avg_trans_cm2s"] * two
    R["gcr_min_max_ratio_free"] = gcr["282.7"]["omni_free_gt10MeV_cm2s"] / gcr["600.0"]["omni_free_gt10MeV_cm2s"]
    R["check_lis_phi0_equals_lis"] = float(np.max(np.abs(force_field_T(Tg, 0.0) / lis_T(Tg) - 1)))

    write_json(R, HERE / "ch04_cutoff_transmission.out.json")
    for k, v in R.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
