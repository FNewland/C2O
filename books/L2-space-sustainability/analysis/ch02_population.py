#!/usr/bin/env python3
"""L2 Chapter 2 -- the debris environment around EOSAT-1's shell.

Computes from an open catalogue snapshot (GCAT, J. C. McDowell, CC BY 4.0; extract made by
ch02_gcat_extract.py from currentcat.tsv dated 2026 Dec 1):

  P1  residence-weighted counts and spatial densities in 25 km bands (150-2000 km), by group
      (payloads P, rocket bodies R, mission-related components C, debris D)
  P2  mean relative speed of a 97.39 deg orbit against the objects of each band (random node)
  P3  WE 2.1: expected encounters / collision probability for EOSAT-1 against catalogued
      objects, constant-shell estimate and trajectory-integrated over 2 yr of operations plus
      natural decay or the 513 x 390 km disposal orbit (mean and solar-minimum density)
  P4  order-of-magnitude cumulative collision probability with objects > 1 cm from end of
      life to re-entry (ESSB-ST-U-007 5.4.2.3 a.2 asks < 1e-3), with the catalogued debris
      distribution scaled to the DISCOS count of 1-10 cm objects  [ASSUMPTION, see text]
  P5  WE 2.2: one-shell source-sink model dN/dt = S - N/tau + alpha N^2 for the 500-525 km
      band: residence time, equilibrium and critical source rate (illustrative inputs)
  P6  residence time in a shell ~ H B / (rho sqrt(mu a)) at 400, 513 and 800 km (Problem 2)

Checks (printed): band volume by exact and thin-shell formulas; residence fractions sum to 1
for every object; O3's published value for the 450-475 km band on 13 Nov 2026 (6226 objects,
4.2e-7 km^-3) as an external benchmark; the constant-shell N reproduced by hand; the k = 0
limit of the source-sink model N = S tau; Monte Carlo v_rel against the closed form for
co-planar-free random nodes, v_rel = 2 v sin(gamma/2).

Usage: python3 ch02_population.py   (writes ch02_population.out.json and .out.txt)
"""
import csv
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l2base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

MU, RE, YEAR = base.MU, base.RE, base.YEAR
RE_KM = RE / 1e3
DATA = HERE / "data" / "gcat_inorbit_20261201.csv"
EDGES = np.arange(150.0, 2000.0 + 1e-9, 25.0)          # km
MID = 0.5 * (EDGES[:-1] + EDGES[1:])
B = 77.9
A_FLIGHT = 0.07          # m2, area behind B (NUMBERS.md N-1)
A_TUMBLE = 0.214         # m2, X-1 / S1a
A_DEB = 0.01             # m2, representative catalogued fragment (~10 cm) [ASSUMPTION]
A_INTACT = (1.0, 10.0, 30.0)   # m2, representative intact object [ASSUMPTION], base 10
# DISCOS "space debris by the numbers", updated 17 Nov 2026 (SOURCES DISCOS2026)
DISCOS = {"catalogued": 47450, "gt10cm": 68450, "1to10cm": 1.5e6, "1mmto1cm": 230e6,
          "fragmentations": 660, "mass_t": 17600}
RNG = np.random.default_rng(20261201)


# ------------------------------------------------------------------ catalogue
def load_catalogue():
    rows = []
    with open(DATA, encoding="utf-8") as fh:
        rd = csv.DictReader(l for l in fh if not l.startswith("#"))
        for r in rd:
            try:
                hp, ha, inc = float(r["perigee_km"]), float(r["apogee_km"]), float(r["inc_deg"])
            except ValueError:
                continue
            rows.append((r["type"][:1], hp, ha, inc))
    return rows


def frac_below(R, a, e):
    """Fraction of an orbit's time spent at radius < R (vectorised over objects)."""
    a = np.asarray(a, float)
    e = np.asarray(e, float)
    R = np.asarray(R, float)
    out = np.where(R >= a * (1 + e), 1.0, 0.0)
    ecc = e > 1e-9
    inside = (R > a * (1 - e)) & (R < a * (1 + e)) & ecc
    with np.errstate(invalid="ignore", divide="ignore"):
        cosE = np.clip((1 - R / a) / np.where(ecc, e, 1.0), -1, 1)
        E = np.arccos(cosE)
        f = (E - e * np.sin(E)) / np.pi
    out = np.where(inside, f, out)
    circ = ~ecc
    out = np.where(circ, np.where(R >= a, 1.0, 0.0), out)
    return out


def residence_matrix(hp, ha, edges=EDGES):
    rp, ra = RE_KM + np.asarray(hp), RE_KM + np.asarray(ha)
    a, e = 0.5 * (rp + ra), (ra - rp) / (ra + rp)
    cum = np.stack([frac_below(RE_KM + h, a, e) for h in edges], axis=1)
    cum = np.maximum.accumulate(cum, axis=1)
    return np.diff(cum, axis=1)          # N x bands


def shell_volume(lo, hi):
    return 4.0 / 3.0 * math.pi * ((RE_KM + hi) ** 3 - (RE_KM + lo) ** 3)


def vrel_mc(i_target_deg, incs, weights, v, n=20000):
    """Mean relative speed for random relative node: v_rel = 2 v sin(gamma/2)."""
    if weights.sum() <= 0:
        return float("nan")
    p = weights / weights.sum()
    idx = RNG.choice(len(incs), size=n, p=p)
    i1, i2 = math.radians(i_target_deg), np.radians(incs[idx])
    dO = RNG.uniform(0, 2 * math.pi, n)
    cosg = math.cos(i1) * np.cos(i2) + math.sin(i1) * np.sin(i2) * np.cos(dO)
    g = np.arccos(np.clip(cosg, -1, 1))
    return float(np.mean(2 * v * np.sin(g / 2)))


# ------------------------------------------------------------------ decay history
def decay_history(ha_km, hp_km, scale, Bc=B):
    ra, rp = RE + ha_km * 1e3, RE + hp_km * 1e3
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)

    def f(t, y):
        a, e = max(y[0], RE + 50e3), min(max(y[1], 0.0), 0.5)
        da, de = base._avg_rates(a, e, Bc, scale)
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (RE + base.H_STOP)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, 300 * YEAR), [a0, max(e0, 0.0)], events=hit, rtol=1e-7,
                    atol=[1.0, 1e-9], max_step=5 * 86400.0, dense_output=True)
    T = sol.t_events[0][0]
    t = np.linspace(0, T, 4000)
    y = sol.sol(t)
    return t / YEAR, y[0], np.clip(y[1], 0, None)


def main():
    out = {"inputs": {}, "checks": {}}
    rows = load_catalogue()
    typ = np.array([r[0] for r in rows])
    hp = np.array([r[1] for r in rows])
    ha = np.array([r[2] for r in rows])
    inc = np.array([r[3] for r in rows])
    leo = (ha < 2000.0) & (hp >= 150.0) & (ha >= hp)
    out["inputs"]["catalogue"] = "GCAT currentcat.tsv 2026-12-01, In Earth orbit, CC BY 4.0"
    out["inputs"]["n_in_orbit_all_regimes"] = int(len(rows))
    out["inputs"]["n_leo_apogee_lt_2000"] = int(leo.sum())
    counts_type_all = {k: int((typ == k).sum()) for k in "PRCD"}
    counts_type_leo = {k: int(((typ == k) & leo).sum()) for k in "PRCD"}
    out["population"] = {"by_type_all": counts_type_all, "by_type_leo": counts_type_leo,
                         "discos_2026_11_17": DISCOS}

    F = residence_matrix(hp[leo], ha[leo])
    out["checks"]["residence_rows_sum_min_max"] = [round(float(F.sum(1).min()), 6),
                                                   round(float(F.sum(1).max()), 6)]
    vol = np.array([shell_volume(lo, hi) for lo, hi in zip(EDGES[:-1], EDGES[1:])])
    vol_thin = 4 * math.pi * (RE_KM + MID) ** 2 * 25.0
    out["checks"]["volume_500_525_exact_vs_thin_km3"] = [float(f"{vol[14]:.4e}"), float(f"{vol_thin[14]:.4e}")]
    tl = typ[leo]
    groups = {"P": tl == "P", "R": tl == "R", "C": tl == "C", "D": tl == "D"}
    Nb = {g: F[m].sum(0) for g, m in groups.items()}
    Ntot = sum(Nb.values())
    dens = Ntot / vol
    dens_deb = Nb["D"] / vol
    dens_int = (Nb["P"] + Nb["R"] + Nb["C"]) / vol

    def band(h):
        return int(np.searchsorted(EDGES, h, side="right") - 1)

    b513, b390, b450 = band(513.0), band(390.0), band(462.5)
    out["P1"] = {
        "band_500_525": {"N": round(float(Ntot[b513]), 1), "N_debris": round(float(Nb["D"][b513]), 1),
                         "density_km3": float(f"{dens[b513]:.3e}"),
                         "density_debris_km3": float(f"{dens_deb[b513]:.3e}"),
                         "volume_km3": float(f"{vol[b513]:.4e}")},
        "band_375_400": {"N": round(float(Ntot[b390]), 1), "density_km3": float(f"{dens[b390]:.3e}"),
                         "density_debris_km3": float(f"{dens_deb[b390]:.3e}")},
        "band_450_475": {"N": round(float(Ntot[b450]), 1), "density_km3": float(f"{dens[b450]:.3e}")},
        "peak_band_km": [float(EDGES[int(np.argmax(dens))]), float(EDGES[int(np.argmax(dens)) + 1])],
        "peak_density_km3": float(f"{dens.max():.3e}"),
        "peak_band_debris_km": [float(EDGES[int(np.argmax(dens_deb))]), float(EDGES[int(np.argmax(dens_deb)) + 1])],
        "peak_density_debris_km3": float(f"{dens_deb.max():.3e}"),
        "ratio_peak_to_513": round(float(dens.max() / dens[b513]), 1),
    }
    out["checks"]["O3_benchmark_450_475_13Nov2026"] = {"O3_N": 6226, "O3_density": 4.2e-7,
                                                       "this_N": round(float(Ntot[b450]), 0),
                                                       "this_density": float(f"{dens[b450]:.2e}")}

    # P2 relative speed per band
    v513 = math.sqrt(MU / (RE + 513e3))
    vrel = np.full(len(MID), np.nan)
    incl = inc[leo]
    for k in range(len(MID)):
        w = F[:, k]
        if w.sum() > 1.0:
            vk = math.sqrt(MU / (RE + MID[k] * 1e3))
            vrel[k] = vrel_mc(97.39, incl, w, vk)
    vrel = np.where(np.isnan(vrel), np.nanmean(vrel), vrel)
    # closed-form check: target i = 90 deg vs a single 90 deg family, random node:
    # mean of 2 v sin(dO/2) over dO uniform = 4v/pi
    chk = vrel_mc(90.0, np.array([90.0]), np.array([1.0]), 7600.0, n=200000)
    out["checks"]["vrel_polar_vs_polar_mc_vs_4v_over_pi"] = [round(chk, 0), round(4 * 7600 / math.pi, 0)]
    out["P2"] = {"v_circ_513_m_s": round(v513, 0), "vrel_band_500_525_m_s": round(float(vrel[b513]), 0),
                 "vrel_band_375_400_m_s": round(float(vrel[b390]), 0),
                 "vrel_band_450_475_m_s": round(float(vrel[b450]), 0)}

    # P3 / P4 expected encounters
    def sigma(a_t, A_i):
        return dens_deb * (math.sqrt(a_t) + math.sqrt(A_DEB)) ** 2 + dens_int * (math.sqrt(a_t) + math.sqrt(A_i)) ** 2

    def rate_profile(a_t, A_i, small_scale=0.0):
        # encounters per year per band, density km^-3 -> m^-3 (1e-9), v m/s, sigma m2
        s = sigma(a_t, A_i) + small_scale * dens_deb * a_t
        return s * 1e-9 * vrel * YEAR

    def integrate(t, a, e, prof):
        rp_km, ra_km = (a * (1 - e) - RE) / 1e3, (a * (1 + e) - RE) / 1e3
        Fh = residence_matrix(rp_km, ra_km)           # time x bands
        lam = Fh @ prof
        return float(np.trapezoid(lam, t))

    hist = {
        "natural_mean": decay_history(513, 513, 1.0),
        "natural_solmin": decay_history(513, 513, base.SOLMIN),
        "disposal_mean": decay_history(513, 390, 1.0),
        "disposal_solmin": decay_history(513, 390, base.SOLMIN),
    }
    out["checks"]["history_lifetimes_yr"] = {k: round(float(v[0][-1]), 2) for k, v in hist.items()}
    T_ACT = 2.0
    P3 = {}
    for a_t, lab in ((A_FLIGHT, "A0.07"), (A_TUMBLE, "A0.214")):
        for A_i in A_INTACT:
            prof = rate_profile(a_t, A_i)
            ops = prof[b513] * T_ACT
            res = {"ops_2yr": float(f"{ops:.3e}"), "rate_513_per_yr": float(f"{prof[b513]:.3e}")}
            for k, (t, a, e) in hist.items():
                n_decay = integrate(t, a, e, prof)
                res[k] = {"decay": float(f"{n_decay:.3e}"), "total": float(f"{ops + n_decay:.3e}"),
                          "P": float(f"{1 - math.exp(-(ops + n_decay)):.3e}"),
                          "const_shell": float(f"{prof[b513] * (T_ACT + t[-1]):.3e}")}
            P3[f"{lab}_Aint{A_i:g}"] = res
    # hand check of constant-shell rate, debris-only term, point target
    hand = dens_deb[b513] * 1e-9 * (math.sqrt(A_FLIGHT) + math.sqrt(A_DEB)) ** 2 * vrel[b513] * YEAR
    out["checks"]["hand_debris_rate_513_A0.07_per_yr"] = float(f"{hand:.3e}")
    # point-target, point-object version (sigma = A only) for the plan's N = S v A t
    point = dens[b513] * 1e-9 * A_FLIGHT * vrel[b513] * YEAR
    out["P3"] = P3
    out["P3_point_target_rate_513_A0.07_per_yr"] = float(f"{point:.3e}")
    out["P3_point_target_16p15yr_A0.07"] = float(f"{point * 16.15:.3e}")
    out["P3_size_factor_intact10_vs_point"] = round((math.sqrt(A_FLIGHT) + math.sqrt(10.0)) ** 2 / A_FLIGHT, 1)

    # P4: >1 cm, end of life to re-entry, tumbling area; debris scaled by DISCOS ratio
    n_deb_cat_all = counts_type_all["D"]
    scale_1cm = DISCOS["1to10cm"] / n_deb_cat_all
    out["P4_scale_1to10cm_per_catalogued_fragment"] = round(scale_1cm, 1)
    P4 = {}
    for A_i in (10.0,):
        prof = rate_profile(A_TUMBLE, A_i, small_scale=scale_1cm)
        prof_flight = rate_profile(A_FLIGHT, A_i, small_scale=scale_1cm)
        P4["rate_513_per_yr_tumble"] = float(f"{prof[b513]:.3e}")
        P4["rate_390band_per_yr_tumble"] = float(f"{prof[b390]:.3e}")
        for k, (t, a, e) in hist.items():
            lam = integrate(t, a, e, prof)
            lam_small = integrate(t, a, e, prof - rate_profile(A_TUMBLE, A_i))
            P4[k] = {"N": float(f"{lam:.3e}"), "Pc": float(f"{1 - math.exp(-lam):.3e}"),
                     "N_small_1to10cm_part": float(f"{lam_small:.3e}"),
                     "N_catalogued_part": float(f"{lam - lam_small:.3e}"),
                     "Pc_flight_area": float(f"{1 - math.exp(-integrate(t, a, e, prof_flight)):.3e}")}
    out["P4"] = P4
    # sensitivity of the end-of-life figure to the assumed intact cross-section
    P4s = {}
    for A_i in A_INTACT:
        prof = rate_profile(A_TUMBLE, A_i, small_scale=scale_1cm)
        P4s[f"Aint{A_i:g}"] = {k: float(f"{1 - math.exp(-integrate(t, a, e, prof)):.3e}")
                               for k, (t, a, e) in hist.items()}
    out["P4_sensitivity_intact_area"] = P4s

    # P5 one-shell model for 500-525 km
    hmid = 512.5e3
    a_m = RE + hmid
    dhdt = float(base.rho(hmid)) * math.sqrt(MU * a_m) / B            # m/s, mean activity
    tau = 25e3 / dhdt / YEAR
    tau_min = tau / base.SOLMIN
    N0 = float(Ntot[b513])
    sig_ii = (2 * math.sqrt(1.0)) ** 2          # 1 m2 objects meeting each other [ASSUMPTION]
    Ffrag = 100.0                               # fragments retained per collision [ASSUMPTION]
    V_m3 = vol[b513] * 1e9
    alpha = Ffrag * 0.5 * sig_ii * vrel[b513] / V_m3 * YEAR         # per object per year
    S_eq = N0 / tau
    S_crit = 1.0 / (4 * alpha * tau ** 2)
    N_crit = 1.0 / (2 * alpha * tau)
    coll_rate = 0.5 * N0 ** 2 * sig_ii * vrel[b513] / V_m3 * YEAR
    out["P5"] = {"tau_band_mean_yr": round(tau, 3), "tau_band_solmin_yr": round(tau_min, 3),
                 "dhdt_mean_km_per_yr": round(dhdt * YEAR / 1e3, 2),
                 "N0": round(N0, 0), "S_equilibrium_per_yr": round(S_eq, 0),
                 "alpha_per_obj_yr": float(f"{alpha:.3e}"),
                 "S_crit_per_yr": float(f"{S_crit:.3e}"), "N_crit": float(f"{N_crit:.3e}"),
                 "S_crit_over_S_eq": round(S_crit / S_eq, 0),
                 "collisions_per_yr_now": float(f"{coll_rate:.3e}"),
                 "inputs": {"sigma_m2": sig_ii, "F_fragments": Ffrag, "B_kg_m2": B}}
    out["checks"]["k0_limit_N_equals_S_tau"] = round(S_eq * tau, 0)
    # same model with tau at solar minimum and B for a fragment (B = 20 kg/m2) for contrast
    tau_frag = 25e3 / (float(base.rho(hmid)) * math.sqrt(MU * a_m) / 20.0) / YEAR
    out["P5"]["tau_band_fragment_B20_mean_yr"] = round(tau_frag, 3)

    # P6 residence time ~ H B / (rho sqrt(mu a)) (time to fall one scale height)
    P6 = {}
    for h in (400.0, 513.0, 800.0):
        i = int(np.searchsorted(base._H0, h * 1e3, side="right") - 1)
        H = float(base._HS[i])
        r = float(base.rho(h * 1e3))
        P6[f"{h:g}km"] = {"H_km": round(H / 1e3, 3), "rho": float(f"{r:.3e}"),
                          "t_H_yr_B77.9": round(H * B / (r * math.sqrt(MU * (RE + h * 1e3))) / YEAR, 3)}
    out["P6"] = P6

    # text and problem values (Chapter 2)
    out["text"] = {
        "ratio_1to10cm_per_catalogued": round(DISCOS["1to10cm"] / DISCOS["catalogued"], 1),
        "ratio_1mm_per_catalogued": round(DISCOS["1mmto1cm"] / DISCOS["catalogued"], 0),
        "sigma_eff_0.07_vs_10_m2": round((math.sqrt(A_FLIGHT) + math.sqrt(10.0)) ** 2, 2),
        "flux_513_m2_yr": float(f"{dens[b513] * 1e-9 * vrel[b513] * YEAR:.3e}"),
        "flux_390band_m2_yr": float(f"{dens[b390] * 1e-9 * vrel[b390] * YEAR:.3e}"),
        "point_rate_390band_A0.07": float(f"{dens[b390] * 1e-9 * vrel[b390] * YEAR * A_FLIGHT:.3e}"),
        "S_crit_over_S_eq_unrounded": round(S_crit / S_eq, 2),
        "F_for_critical_now": round(Ffrag * S_crit / S_eq, 0),
        "P5_wing_hits_2yr": float(f"{1.5e-5 * 0.5 * 0.2859 * 2:.3e}"),
        "reduction_disposal_mean": round(P3["A0.07_Aint10"]["natural_mean"]["total"] / P3["A0.07_Aint10"]["disposal_mean"]["total"], 1),
        "reduction_disposal_solmin": round(P3["A0.07_Aint10"]["natural_solmin"]["total"] / P3["A0.07_Aint10"]["disposal_solmin"]["total"], 1),
        "gcat_fraction_of_discos_catalogued": round(len(rows) / DISCOS["catalogued"], 3),
    }
    # profile for figures
    prof_out = {"edges_km": EDGES.tolist(), "N_by_group": {g: [round(float(x), 2) for x in v] for g, v in Nb.items()},
                "density_km3": [float(f"{x:.4e}") for x in dens],
                "vrel_m_s": [round(float(x), 0) for x in vrel]}
    with open(HERE / "ch02_profile.out.json", "w", encoding="utf-8") as fh:
        json.dump(prof_out, fh, indent=1)
    with open(HERE / "ch02_population.out.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    txt = json.dumps(out, indent=2)
    with open(HERE / "ch02_population.out.txt", "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(txt)


if __name__ == "__main__":
    main()
