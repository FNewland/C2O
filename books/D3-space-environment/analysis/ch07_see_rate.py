#!/usr/bin/env python3
"""D3 Chapter 7 -- single-event upset rate of the EOSAT-1 OBC SDRAM.

Inputs
  * Trapped protons: AP-8 MIN orbit-averaged and along-track spectra
    (analysis/data/ch06_spectra.json), transported to the OBC through the
    Chapter 6 sector shield distribution (analysis/data/ch06_sector_sigma.npy).
  * Galactic cosmic rays: Badhwar-O'Neill 2020 local interstellar spectra
    (Slaba and Whitman 2020, NTRS 20200003201, Table B1), used (a) unmodulated
    as an upper bound and (b) with the force-field approximation at an assumed
    modulation potential of 400 MV [ASSUMPTION, illustrative].
  * Solar energetic particles: CREME96 worst-week fluxes for H, He, C, N, O, Fe
    (ECSS-E-ST-10-04 Table B-12; all ions fully ionised).
  * Geomagnetic shielding: vertical Stormer cutoff P_c = 16/L^2 GV along the
    7-day track (ECSS-E-ST-10-04 eq. B-14).
  * Device: generic commercial SDRAM, per-bit Weibull cross sections for heavy
    ions and protons [ASSUMPTION, PLAN open question Q4], 256 MB per OBC
    (manual/04_obdh.md).
Method
  * Heavy-ion LET in Si = Z^2 x proton electronic stopping (NIST PSTAR) at the
    same energy per nucleon (Bethe velocity scaling; effective-charge reduction
    ignored, which overstates LET at low energy, conservative).
  * Ion transport by range scaling R_ion = (A/Z^2) R_p at the same MeV/n.
  * Heavy-ion rate for a thin sensitive volume (ECSS-E-HB-10-12 eq. 16,
    effective LET L/cos theta): R = int dPhi/dL int_0^1 sigma(L/mu) mu dmu dL,
    the thin-RPP limit of the ECSS-E-ST-10-12 9.5.2 RPP methods; checked against
    a step cross section (closed form) and a Monte Carlo of isotropic tracks.
  * Proton rate: R = int (dPhi/dE) sigma_p(E) dE (ECSS-E-ST-10-12 9.5.3a.2).
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, HERE / fn)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


ch05 = _load("ch05", "ch05_range_energy.py")
dd = _load("dd", "ch06_dose_depth.py")

DAY = 86400.0
YEAR = 365.25 * DAY
M_N = 931.494          # MeV per nucleon (mass unit) for rigidity and force field
M_P = 938.272          # MeV, proton rest mass in the BON LIS formula
BITS = 256 * 2**20 * 8  # 256 MB EDAC RAM per OBC
SIM_RATE = 1.5e-4      # s^-1, obdh_basic.py

# Device [ASSUMPTION]: generic commercial SDRAM, per bit
HI = {"sigma_sat": 1.0e-10, "L0": 0.5, "W": 15.0, "s": 1.5}      # cm^2/bit, MeV cm^2/mg
PR = {"sigma_sat": 2.0e-15, "E0": 5.0, "W": 30.0, "s": 1.2}      # cm^2/bit, MeV
SEL = {"sigma_sat": 1.0e-5, "L0": 8.0, "W": 30.0, "s": 2.0}      # cm^2/device
N_DEV = 2               # two 1 Gb SDRAM devices make 256 MB [ASSUMPTION]

# BON2020 LIS parameters (Table B1): Z: (j0, gamma, delta); A = mass number used
BON = {1: (9.35958e-4, 2.80583, 2.12), 2: (5.31867e-5, 2.78079, -2.04), 3: (1.60292e-7, 3.11530, 1.86),
       4: (9.40500e-8, 3.04829, 1.95), 5: (2.19596e-7, 3.05504, 0.78), 6: (1.65248e-6, 2.72725, -1.40),
       7: (3.15343e-7, 2.89393, -1.66), 8: (1.78878e-6, 2.69771, -1.95), 9: (1.89162e-8, 3.02882, 0.26),
       10: (2.47948e-7, 2.73606, -1.25), 11: (4.00947e-8, 2.78163, -1.95), 12: (2.86573e-7, 2.74120, -1.57),
       13: (4.88895e-8, 2.79137, -1.20), 14: (2.71499e-7, 2.65875, -1.80), 15: (7.00114e-9, 3.07083, 1.76),
       16: (5.86173e-8, 2.70070, -1.74), 17: (6.09709e-9, 3.10022, 0.78), 18: (1.32512e-8, 3.00133, 2.75),
       19: (8.60410e-9, 3.06630, 0.29), 20: (3.14380e-8, 2.73290, -1.88), 21: (4.02263e-9, 3.05437, -1.18),
       22: (1.26982e-8, 3.03093, -1.10), 23: (6.53956e-9, 3.01542, -1.39), 24: (1.69119e-8, 2.91752, -1.21),
       25: (1.39910e-8, 2.79527, -0.88), 26: (1.91393e-7, 2.61473, -2.68), 27: (9.70709e-10, 2.65139, -2.98),
       28: (1.18883e-8, 2.53385, -3.71)}
A_OF = {1: 1, 2: 4, 3: 7, 4: 9, 5: 11, 6: 12, 7: 14, 8: 16, 9: 19, 10: 20, 11: 23, 12: 24, 13: 27,
        14: 28, 15: 31, 16: 32, 17: 35, 18: 40, 19: 39, 20: 40, 21: 45, 22: 48, 23: 51, 24: 52,
        25: 55, 26: 56, 27: 59, 28: 58}
# CREME96 worst-week fluxes, ECSS-E-ST-10-04 Table B-12 (# m^-2 s^-1 sr^-1 (MeV/n)^-1)
WW_E = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400,
                 500, 600, 700, 800, 900, 1000, 2000, 3000, 4000, 5000, 6000.0])
WW = {
    1: [4.64e7, 2.28e7, 1.41e7, 9.77e6, 7.19e6, 5.51e6, 4.36e6, 3.53e6, 2.91e6, 2.44e6, 6.61e5, 2.74e5,
        1.38e5, 7.90e4, 4.88e4, 3.20e4, 2.20e4, 1.56e4, 1.14e4, 1.27e3, 3.16e2, 1.13e2, 4.79e1, 2.13e1,
        1.19e1, 7.20, 4.62, 3.11, 2.30e-1, 5.00e-2, 1.69e-2, 7.31e-3, 3.68e-3],
    2: [2.36e6, 9.53e5, 5.12e5, 3.14e5, 2.09e5, 1.47e5, 1.08e5, 8.13e4, 6.29e4, 4.96e4, 5.20e3, 1.13e3,
        3.81e2, 1.64e2, 8.27e1, 4.63e1, 2.80e1, 1.80e1, 1.21e1, 8.86e-1, 1.92e-1, 6.50e-2, 2.80e-2,
        1.41e-2, 7.89e-3, 4.77e-3, 3.06e-3, 2.06e-3, 1.51e-4, 3.27e-5, 1.11e-5, 4.78e-6, 2.40e-6],
    6: [2.75e4, 1.11e4, 5.97e3, 3.66e3, 2.44e3, 1.72e3, 1.26e3, 9.48e2, 7.33e2, 5.78e2, 6.06e1, 1.32e1,
        4.45, 1.92, 9.65e-1, 5.40e-1, 3.26e-1, 2.09e-1, 1.41e-1, 1.03e-2, 2.24e-3, 7.58e-4, 3.27e-4,
        1.64e-4, 9.20e-5, 5.56e-5, 3.57e-5, 2.40e-5, 1.76e-6, 3.82e-7, 1.29e-7, 5.57e-8, 2.80e-8],
    7: [7.04e3, 2.85e3, 1.53e3, 9.39e2, 6.25e2, 4.40e2, 3.22e2, 2.43e2, 1.88e2, 1.48e2, 1.55e1, 3.37,
        1.14, 4.92e-1, 2.47e-1, 1.38e-1, 8.36e-2, 5.37e-2, 3.61e-2, 2.65e-3, 5.74e-4, 1.94e-4, 8.38e-5,
        4.21e-5, 2.36e-5, 1.43e-5, 9.14e-6, 6.15e-6, 4.51e-7, 9.79e-8, 3.31e-8, 1.43e-8, 7.18e-9],
    8: [5.84e4, 2.36e4, 1.27e4, 7.79e3, 5.19e3, 3.65e3, 2.67e3, 2.02e3, 1.56e3, 1.23e3, 1.29e2, 2.80e1,
        9.45, 4.08, 2.05, 1.15, 6.94e-1, 4.45e-1, 2.99e-1, 2.20e-2, 4.76e-3, 1.61e-3, 6.95e-4, 3.50e-4,
        1.96e-4, 1.18e-4, 7.58e-5, 5.10e-5, 3.74e-6, 8.12e-7, 2.75e-7, 1.18e-7, 5.96e-8],
    26: [1.57e4, 6.34e3, 3.41e3, 2.09e3, 1.39e3, 9.80e2, 7.17e2, 5.41e2, 4.19e2, 3.30e2, 4.93e1, 1.07e1,
         3.63, 1.57, 7.91e-1, 4.43e-1, 2.68e-1, 1.72e-1, 1.16e-1, 1.28e-2, 4.00e-3, 1.76e-3, 9.28e-4,
         5.51e-4, 3.54e-4, 2.42e-4, 1.73e-4, 1.28e-4, 1.76e-5, 5.51e-6, 2.42e-6, 1.28e-6, 7.58e-7],
}


def weibull(x, sat, x0, w, s):
    x = np.asarray(x, float)
    return np.where(x > x0, sat * (1 - np.exp(-(np.clip(x - x0, 0, None) / w) ** s)), 0.0)


def rigidity_GV(T_n, A, Z):
    return (A / Z) * np.sqrt(T_n * (T_n + 2 * M_N)) / 1000.0


# Normalisation: with T + m in MeV the tabulated j0 do not give the absolute LIS of
# the paper's Figure 15; with T + m in GeV and the result read per cm^2 the shape and
# the H/He ratio match, and a single factor BON_NORM brings the curve onto Figure 15
# (E^2.7 x flux: protons 1.75e9 at the peak, 3.1e8 at 1 GeV; helium 0.99e8 at the peak,
# values read from the published figure).  See check_bon_norm in the output.
BON_NORM = 2.24


def bon_lis(T, Z):
    j0, g, d = BON[Z]
    beta = np.sqrt(T * (T + 2 * M_P)) / (T + M_P)
    return BON_NORM * 1e4 * j0 * beta**d * ((T + M_P) / 1000.0) ** (-g)   # /(m^2 MeV/n sr s)


def force_field(T, Z, phi_MV):
    A = A_OF[Z]
    Phi = Z / A * phi_MV
    Tl = T + Phi
    return bon_lis(Tl, Z) * T * (T + 2 * M_N) / (Tl * (Tl + 2 * M_N))


def to_omni(j):
    return 4 * np.pi * j * 1e-4    # /(cm^2 s MeV/n)


def ion_let_hist(T, dPhi, Z, A, shield_sig, Lbins):
    """Histogram of transmitted LET (Si) for an ion species: shield_sig is an array of
    areal densities (rays, equal weight)."""
    pAl, pSi = ch05.table("pstar", "Al"), ch05.table("pstar", "Si")
    Rp = pAl.range(np.minimum(T, 9.9e3))    # PSTAR table ends at 10 GeV
    H = np.zeros(len(Lbins) - 1)
    for x in shield_sig:
        Rres = Rp - x * Z**2 / A
        m = Rres > pAl.R[0]
        Tres = np.where(m, pAl.energy(np.where(m, Rres, pAl.R[0])), 0)
        Tres = np.where(T > 9.9e3, T, Tres)  # above table: energy loss negligible
        L = np.where(Tres > 0, Z**2 * pSi.stopping(np.minimum(np.maximum(Tres, 1e-3), 9.9e3), "el") / 1000, 0)
        w = dPhi * np.gradient(T)
        H += np.histogram(L[Tres > 0], bins=Lbins, weights=w[Tres > 0])[0]
    return H / len(shield_sig)


def thin_rate(Lc, dphi_bin, sigfun, nmu=400):
    mu = (np.arange(nmu) + 0.5) / nmu
    seff = np.array([np.mean(sigfun(L / mu) * mu) for L in Lc])
    return float(np.sum(dphi_bin * seff)), seff


def main():
    res = {"device_assumption": {"HI": HI, "PR": PR, "SEL": SEL, "bits": BITS, "n_dev": N_DEV}}
    d = json.loads((HERE / "data" / "ch06_spectra.json").read_text())
    sig_rays = np.load(HERE / "data" / "ch06_sector_sigma.npy")[:, 3]
    rng = np.random.default_rng(7)
    rays = rng.choice(sig_rays, 300, replace=False)
    res["rays_used"] = 300
    res["rays_sigma_mean_check"] = [float(np.mean(sig_rays)), float(np.mean(rays))]
    L_all = np.array(d["L_all"])
    Pc = np.where(L_all > 900, 0.0, 16.0 / L_all**2)

    # ---------------- Weibull fit demonstration (synthetic test data, labelled as such)
    true = (2.0e-9, 1.2, 18.0, 1.6)
    Lt = np.array([1.8, 2.8, 5.0, 8.0, 12.0, 20.0, 28.0, 40.0, 60.0, 80.0])
    sig_t = weibull(Lt, *true) * np.exp(rng.normal(0, 0.15, len(Lt)))
    p0 = (1e-9, 1.0, 10.0, 1.5)
    f = lambda L, a, b, c, e: np.log(weibull(L, 10**a, b, c, e) + 1e-30)
    popt, _ = curve_fit(f, Lt, np.log(sig_t), p0=(-9, 1.0, 10.0, 1.5),
                        bounds=([-12, 0.0, 1.0, 0.5], [-6, 1.75, 100, 5]))
    res["weibull_demo"] = {"true": true, "L": Lt.tolist(), "sigma": sig_t.tolist(),
                           "fit": [10**popt[0], popt[1], popt[2], popt[3]]}
    # critical charge from threshold LET with a 1 um collection depth
    res["Qcrit_fC_from_L0_1um"] = float(ch05.let_to_charge_pc_per_um(HI["L0"]) * 1.0 * 1000)

    # ---------------- trapped protons
    EP = np.array(d["EP"])
    Eg, dF, _ = dd.differential(EP, np.array(d["ap8min_int_avg"]), 400)
    pAl = ch05.table("pstar", "Al")
    seff_p = np.zeros_like(Eg)
    for x in rays:
        seff_p += weibull(pAl.residual(Eg, x), PR["sigma_sat"], PR["E0"], PR["W"], PR["s"])
    seff_p /= len(rays)
    r_trap = float(np.trapezoid(dF * seff_p, Eg))          # /bit/s orbit average
    res["trapped_p_rate_bit_day"] = r_trap * DAY
    # along-track (1 day) for the figure
    P = np.array(d["series"]["p"])
    rt = []
    for k in range(P.shape[1]):
        if (P[:, k] > 0).sum() < 3:
            rt.append(0.0)
            continue
        e2, df2, _ = dd.differential(EP, P[:, k], 400)
        rt.append(float(np.nan_to_num(np.trapezoid(np.nan_to_num(df2) * np.interp(e2, Eg, seff_p), e2))))
    rt = np.array(rt)
    res["trapped_rate_series_mean_bit_day"] = float(rt.mean() * DAY)
    res["trapped_peak_over_mean"] = float(rt.max() / rt.mean())
    res["frac_day_trapped_rate_gt_mean"] = float(np.mean(rt > rt.mean()))

    # ---------------- heavy ions: GCR (LIS bound, force field 400 MV) and SEP worst week
    Lbins = np.logspace(-3, 2.2, 260)
    Lc = np.sqrt(Lbins[1:] * Lbins[:-1])
    T = np.logspace(0, 5, 500)

    def transmitted(Tn, A, Z, pc_vals):
        Rg = rigidity_GV(Tn, A, Z)
        return np.array([np.mean(pc_vals < r) for r in Rg])

    pc_sample = Pc[::4]
    out = {}
    for case in ("LIS", "FF400"):
        Htot = np.zeros(len(Lc))
        Hz = {}
        for Z in BON:
            A = A_OF[Z]
            j = bon_lis(T, Z) if case == "LIS" else force_field(T, Z, 400.0)
            dphi = to_omni(j) * transmitted(T, A, Z, pc_sample)
            H = ion_let_hist(T, dphi, Z, A, rays, Lbins)
            Hz[Z] = H
            Htot += H
        out[case] = (Htot, Hz)
    sig_hi = lambda L: weibull(L, HI["sigma_sat"], HI["L0"], HI["W"], HI["s"])
    for case, (H, Hz) in out.items():
        r, seff = thin_rate(Lc, H, sig_hi)
        res[f"gcr_{case}_rate_bit_day"] = r * DAY
        res[f"gcr_{case}_flux_LET_gt_1"] = float(H[Lc > 1].sum())
        res[f"gcr_{case}_flux_LET_gt_10"] = float(H[Lc > 10].sum())
        res[f"gcr_{case}_flux_LET_gt_30"] = float(H[Lc > 30].sum())
        res[f"gcr_{case}_proton_alpha_share_of_rate"] = float(
            np.sum((Hz[1] + Hz[2]) * seff) / np.sum(H * seff))
        res[f"gcr_{case}_FeGroup_share_of_rate"] = float(
            np.sum(sum(Hz[z] for z in range(20, 29)) * seff) / np.sum(H * seff))
    res["gcr_LIS_integral_LET_spectrum"] = {"L": Lc.tolist(),
                                            "F_gt_L": np.cumsum(out["LIS"][0][::-1])[::-1].tolist(),
                                            "F_gt_L_FF400": np.cumsum(out["FF400"][0][::-1])[::-1].tolist()}
    # SEP worst week (ions Z>1 via LET; protons via sigma_p(E))
    Hsep = np.zeros(len(Lc))
    for Z in (2, 6, 7, 8, 26):
        A = A_OF[Z]
        j = np.exp(np.interp(np.log(T), np.log(WW_E), np.log(WW[Z]), right=-np.inf))
        dphi = to_omni(j) * transmitted(T, A, Z, pc_sample)
        Hsep += ion_let_hist(T, dphi, Z, A, rays, Lbins)
    r_sep_hi, _ = thin_rate(Lc, Hsep, sig_hi)
    jp = np.exp(np.interp(np.log(Eg), np.log(WW_E), np.log(WW[1])))
    dphip = to_omni(jp) * transmitted(Eg, 1, 1, pc_sample)
    r_sep_p = float(np.trapezoid(dphip * seff_p, Eg))
    res["sep_ww_heavy_rate_bit_day"] = r_sep_hi * DAY
    res["sep_ww_proton_rate_bit_day"] = r_sep_p * DAY
    res["sep_ww_LET_spectrum_F_gt_L"] = np.cumsum(Hsep[::-1])[::-1].tolist()

    # ---------------- totals and comparison with the simulator
    r_q_lis = res["trapped_p_rate_bit_day"] + res["gcr_LIS_rate_bit_day"]
    r_q_ff = res["trapped_p_rate_bit_day"] + res["gcr_FF400_rate_bit_day"]
    res["quiet_rate_bit_day_LIS"] = r_q_lis
    res["quiet_rate_bit_day_FF400"] = r_q_ff
    res["quiet_upsets_per_day_256MB_LIS"] = r_q_lis * BITS
    res["quiet_upsets_per_day_256MB_FF400"] = r_q_ff * BITS
    res["sim_upsets_per_day"] = SIM_RATE * DAY
    res["sim_rate_bit_day"] = SIM_RATE * DAY / BITS
    res["ratio_sim_over_LIS"] = SIM_RATE * DAY / (r_q_lis * BITS)
    res["sep_ww_upsets_per_day_256MB"] = (r_sep_hi + r_sep_p) * DAY * BITS + r_q_lis * BITS
    res["sep_ww_factor_over_quiet"] = res["sep_ww_upsets_per_day_256MB"] / (r_q_lis * BITS)
    res["trapped_share_LIS"] = res["trapped_p_rate_bit_day"] / r_q_lis

    # ---------------- along-track total (trapped + GCR LIS by local cutoff) for the figure
    # GCR rate as a function of cutoff: compute on a grid of P_c
    pcg = np.array([0, 0.05, 0.1, 0.2, 0.4, 0.7, 1, 1.5, 2, 3, 4, 6, 8, 10, 12, 14, 16])
    gr = []
    for pc in pcg:
        Htot = np.zeros(len(Lc))
        for Z in BON:
            A = A_OF[Z]
            dphi = to_omni(bon_lis(T, Z)) * (rigidity_GV(T, A, Z) > pc)
            Htot += ion_let_hist(T, dphi, Z, A, rays[:60], Lbins)
        gr.append(thin_rate(Lc, Htot, sig_hi)[0])
    gr = np.array(gr)
    Lser = np.array(d["series"]["L"])
    pcs = np.where(Lser > 90, 0.0, 16 / Lser**2)
    gser = np.interp(pcs, pcg, gr)
    res["series_rate"] = {"trapped": (rt * DAY).tolist(), "gcr": (gser * DAY).tolist()}
    res["gcr_rate_vs_cutoff"] = {"pc": pcg.tolist(), "rate_bit_day": (gr * DAY).tolist()}
    res["gcr_polar_over_mean"] = float(gr[0] / np.interp(Pc, pcg, gr).mean())

    # ---------------- checks
    # independent route for the normalisation: Chapter 4's proton LIS (Corti et al. 2016), if present
    try:
        sp4 = importlib.util.spec_from_file_location("c4", HERE / "ch04_cutoff_transmission.py")
        c4 = importlib.util.module_from_spec(sp4)
        sp4.loader.exec_module(c4)
        res["check_bon_vs_corti_proton_lis"] = {
            str(Tg): float(bon_lis(np.array([Tg * 1000.0]), 1)[0] / (c4.lis_T(np.array([Tg]))[0] / 1000.0))
            for Tg in (0.3, 1.0, 3.0, 10.0, 30.0)}
    except Exception as exc:          # Chapter 4 script absent or changed
        res["check_bon_vs_corti_proton_lis"] = f"not run: {exc}"
    Tq = np.logspace(2, 6, 400)
    pk = Tq**2.7 * bon_lis(Tq, 1)
    pkhe = Tq**2.7 * bon_lis(Tq, 2)
    res["check_bon_norm"] = {"p_peak": float(pk.max()), "p_peak_T": float(Tq[pk.argmax()]),
                             "p_1GeV": float(1000**2.7 * bon_lis(np.array([1000.0]), 1)[0]),
                             "he_peak": float(pkhe.max()), "he_peak_T": float(Tq[pkhe.argmax()]),
                             "figure15_read": {"p_peak": 1.75e9, "p_1GeV": 3.1e8, "he_peak": 0.99e8}}
    # (1) step cross section: thin-RPP rate closed form for a single-LET beam
    #     sigma = s0 for L/mu > L0: rate per unit omni flux = s0/2 * (1 - (L0... ) ) -> for L >= L0: s0/2;
    #     for L < L0: s0 * int_0^{L/L0} mu dmu = s0/2 (L/L0)^2
    s0, L0 = 1.0, 10.0
    step = lambda L: np.where(L > L0, s0, 0.0)
    num = [thin_rate(np.array([L]), np.array([1.0]), step, nmu=20000)[0] for L in (2.0, 5.0, 20.0)]
    ana = [s0 / 2 * min(1, (L / L0) ** 2) for L in (2.0, 5.0, 20.0)]
    res["check_step"] = {"numeric": num, "closed_form": ana}
    # (2) Monte Carlo of isotropic tracks through a thin plate (l=w=1, h=0.01), upset if
    #     L * chord >= L0 * h (critical energy), compared with the cosine-law integral
    n = 400000
    u = rng.random(n)
    mu = np.sqrt(u)          # cosine-weighted crossing directions through a plane
    Lb = 5.0
    chord = 0.01 / mu
    mc = np.mean(Lb * chord >= L0 * 0.01) * 0.5 * s0     # flux through both faces: A/4 = S/2
    res["check_mc_plate"] = {"mc": float(mc), "closed_form": s0 / 2 * (Lb / L0) ** 2}
    # (3) SEL probability over 2 years for the device pair (GCR LIS bound, SEP worst week x1)
    sig_sel = lambda L: weibull(L, SEL["sigma_sat"], SEL["L0"], SEL["W"], SEL["s"])
    r_sel = thin_rate(Lc, out["LIS"][0], sig_sel)[0] * N_DEV
    r_sel_ww = thin_rate(Lc, Hsep, sig_sel)[0] * N_DEV
    res["sel_rate_per_day_LIS"] = r_sel * DAY
    res["sel_expected_2yr"] = r_sel * 2 * YEAR + r_sel_ww * 7 * DAY
    res["sel_P_atleast1_2yr"] = 1 - np.exp(-res["sel_expected_2yr"])
    (HERE / "ch07_see_rate.out.json").write_text(json.dumps(res, indent=1, default=float))
    skip = ("gcr_LIS_integral_LET_spectrum", "series_rate", "sep_ww_LET_spectrum_F_gt_L")
    for k, v in res.items():
        if k not in skip:
            print(k, v)


if __name__ == "__main__":
    main()
