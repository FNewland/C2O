#!/usr/bin/env python3
"""L2 Chapter 9 -- collision avoidance as a shared responsibility (EOSAT-1 numbers).

Computes every number quoted in Chapter 9 and writes ch09_collision.out.json:

  C1  Pc of a sample conjunction (2-D, numerical integration over the hard-body disc) and
      the small-HBR closed form; Pc vs covariance scale (dilution) and its maximum.
  C2  Alert-rate and risk-reduction formulas for a Pc threshold (isotropic/anisotropic
      Gaussian, small HBR): fraction of risk removed = 1 - P_th/Pc_max; alert rate upper
      bound = lambda_coll / (e * P_th). Evaluated for EOSAT-1 against the catalogued
      population at 513 km.
  C3  CAM capability: Clohessy-Wiltshire along-track displacement after a tangential
      impulse; dv for 500 m at 1, 2, 3 orbits; burn times; the ESSB-ST-U-007 12-hour
      warning timeline; ESA's missed-CAM estimate.
  C4  Untracked (>1 cm) exposure: effective flux calibrated on ESA's published small-satellite
      cumulative-Pc curve (ESA-TECQI-HO-2025-003724 slide 16) using the area-independence of
      the decay-integrated Pc; cross-check from DISCOS ratios; cumulative Pc after end of
      life with and without disposal against ESSB-ST-U-007 5.4.2.3 a.2 (1e-3).
  C5  Encounters with the dense 450-500 km shells during natural decay and after the
      disposal burn (residence-weighted slicing of the orbit-averaged decay).

Only stdlib + numpy/scipy/pyyaml. Decay physics is imported from 00_baseline_check.py.
Usage: python3 ch09_collision.py
"""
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

MU, RE, YEAR, G0 = base.MU, base.RE, base.YEAR, base.G0
SOLMIN = base.SOLMIN


def r3(x, n=3):
    return float(f"{x:.{n}g}")


# ------------------------------------------------------------------ inputs
orbit = base.load("orbit.yaml")
prop = base.load("subsystems/prop.yaml")
geom = base.load("geometry.yaml")
H0 = float(orbit["altitude_km"]) * 1e3          # 513 km [C]
M_DRY = float(prop["sc_dry_mass_kg"])           # 12.0 kg [C]
M_WET = M_DRY + float(prop["propellant_mass_kg"])  # 12.378 kg [C]
F_N1 = float(prop["thrust_n"])                  # 0.80 mN iodine thruster, N1 mode [C]
# Former blowdown module, held for the comparison row (_prop_baselines.FORMER_MONOPROP)
import sys  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prop_baselines import FORMER_MONOPROP as FM  # noqa: E402
F_BOL = FM["thrust_bol_n"]                      # 0.33 N former [C]
F_EOL = F_BOL * FM["tank_pressure_eol_bar"] / FM["tank_pressure_bol_bar"]   # 0.14 N former
M_WET_FORMER = FM["sc_dry_mass_kg"] + FM["propellant_mass_kg"]             # 12.40 kg former
B = 77.9                                        # kg/m2 [C]
A_TUMBLE = 0.214                                # m2 [X-1], NUMBERS S1a
HBR = 0.5                                       # m [X-2]
HBR_INTACT = 1.0                                # m [X-2]
CAM_ALLOC = 0.6                                 # m/s for 6 events (prop.yaml dV budget)
N_CAM_ALLOC = 6
GAP_MAX_MIN, GAP_MED_MIN = 79.0, 33.0          # orbit.yaml pass_gap_analysis comment [C]
WARMUP_MIN = 13.0                               # reservoir warm-up, design note 11.7 [C]
PREHEAT_MIN_FORMER = 20.0                       # former catbed preheat ~20 min [C]

# Catalogued spatial density, O3 Ch 5 worked example (Orrery snapshot 13 Nov 2026):
S_BANDS = [  # (h_lo km, h_hi km, density km^-3, label)
    (450.0, 475.0, 4.2e-7, "O3: 450-475 km band"),
    (475.0, 500.0, 2.7e-7, "O3: 475-500 km band"),
    (500.0, 900.0, 5.0e-8, "O3: typical 500-900 km band (upper value of 3-5e-8)"),
]
S_LOW_ASSUMED = 5.0e-8   # [ASSUMPTION] below 450 km, not given by O3
S_CAT_513 = 5.0e-8       # [E] O3 upper value for 500-900 km
V_REL = 7.6              # km/s [E] O3 Ch 5: crossing nodes meet at about v (~7.6 km/s)
A_CAT_MEAN = 1.0         # m2 [ASSUMPTION] mean cross-section of catalogued objects near 513 km
A_STARLINK = 30.0        # m2 [E] O3 Ch 5 bus table (Starlink V2 Mini); 450-500 km bands are almost all Starlink

# DISCOS2026 (updated 17 Nov 2026): catalogued 47450; >10 cm 68450; 1-10 cm 1.5e6
N_CATALOGUED, N_GT10, N_1_10 = 47450.0, 68450.0, 1.5e6

# ESA small-satellite curve (ESACubeSatSDM2025 slide 16, MASTER 2024-08 population):
PC_6U_ESA_513 = 1.2e-4       # read from the figure at 513 km for "6U, 0.0112 m2/kg"
AM_6U_ESA = 0.0112           # m2/kg (figure legend)
M_6U_ASSUMED = (8.0, 10.0, 12.0)   # [ASSUMPTION] 6U mass; nominal 10 kg
CD = 2.2

P_TH = 1e-4                  # ESSB-ST-U-007 5.3.3.3a; NASA CA handbook


# ------------------------------------------------------------------ C1 Pc
def pc_numeric(xm, zm, sx, sz, R, n=801):
    """2-D Pc: integrate the bivariate normal (miss xm,zm; sigmas sx,sz) over a disc R."""
    r = np.linspace(0, R, n)
    th = np.linspace(0, 2 * np.pi, 721)
    rr, tt = np.meshgrid(r, th, indexing="ij")
    x, z = rr * np.cos(tt), rr * np.sin(tt)
    f = np.exp(-0.5 * (((x - xm) / sx) ** 2 + ((z - zm) / sz) ** 2)) / (2 * np.pi * sx * sz)
    inner = np.trapezoid(f * rr, th, axis=1)
    return float(np.trapezoid(inner, r))


def pc_small(xm, zm, sx, sz, R):
    return R * R / (2 * sx * sz) * math.exp(-0.5 * ((xm / sx) ** 2 + (zm / sz) ** 2))


def c1():
    xm, zm = 40.0, 150.0       # m, miss components in the encounter plane [A]
    sx, sz = 50.0, 300.0       # m, 1-sigma of the combined covariance [A]
    pc05 = pc_numeric(xm, zm, sx, sz, HBR)
    pc05s = pc_small(xm, zm, sx, sz, HBR)
    pc10 = pc_numeric(xm, zm, sx, sz, HBR_INTACT)
    pc10s = pc_small(xm, zm, sx, sz, HBR_INTACT)
    miss = math.hypot(xm, zm)
    # dilution: scale both sigmas by k
    ks = np.logspace(-2, 1.5, 400)
    pcs = np.array([pc_small(xm, zm, k * sx, k * sz, HBR) for k in ks])
    kmax = float(ks[np.argmax(pcs)])
    # analytic: Pc(k) = R^2/(2 k^2 sx sz) exp(-q/(2k^2)), q = (xm/sx)^2+(zm/sz)^2 -> k^2 = q/2
    q = (xm / sx) ** 2 + (zm / sz) ** 2
    k_an = math.sqrt(q / 2)
    pc_max_an = HBR ** 2 / (2 * k_an ** 2 * sx * sz) * math.exp(-1)
    # limiting case: zero miss, isotropic sigma >> R: Pc = 1 - exp(-R^2/2s^2) ~ R^2/2s^2
    s_iso = 100.0
    lim_num = pc_numeric(0.0, 0.0, s_iso, s_iso, HBR)
    lim_exact = 1 - math.exp(-HBR ** 2 / (2 * s_iso ** 2))
    return {
        "inputs": {"miss_x_m": xm, "miss_z_m": zm, "sigma_x_m": sx, "sigma_z_m": sz,
                   "HBR_m": HBR, "HBR_intact_m": HBR_INTACT},
        "miss_distance_m": round(miss, 1),
        "Pc_HBR0p5_numeric": r3(pc05), "Pc_HBR0p5_smallR": r3(pc05s),
        "Pc_HBR1p0_numeric": r3(pc10), "Pc_HBR1p0_smallR": r3(pc10s),
        "ratio_HBR1_to_HBR0p5": round(pc10 / pc05, 2),
        "dilution_k_at_max_numeric": round(kmax, 3), "dilution_k_at_max_analytic": round(k_an, 3),
        "Pc_max_over_scale_HBR0p5": r3(pc_max_an),
        "check_zero_miss_iso100_numeric": r3(lim_num), "check_zero_miss_iso100_exact": r3(lim_exact),
    }


# ------------------------------------------------------------------ C2 alert rate
def c2():
    F_cat = S_CAT_513 * V_REL * YEAR                 # encounters per km2 per year
    lam_hbr05 = F_cat * math.pi * (HBR * 1e-3) ** 2
    lam_hbr10 = F_cat * math.pi * (HBR_INTACT * 1e-3) ** 2
    nmax05 = lam_hbr05 / (math.e * P_TH)
    nmax10 = lam_hbr10 / (math.e * P_TH)
    # sigma at which the maximum occurs (isotropic): sigma^2 = R^2/(2 e Pth)
    s_star05 = math.sqrt(HBR ** 2 / (2 * math.e * P_TH))
    s_star10 = math.sqrt(HBR_INTACT ** 2 / (2 * math.e * P_TH))
    # largest isotropic sigma for which any alert at 1e-4 is possible: R^2/(2 s^2) = Pth
    s_lim05 = math.sqrt(HBR ** 2 / (2 * P_TH))
    # examples of risk removed at threshold for isotropic sigma (fraction = 1 - Pth/Pcmax)
    ex = {}
    for s in (10.0, 20.0, 35.0, 50.0, 100.0):
        pcmax = HBR ** 2 / (2 * s * s)
        frac = max(0.0, 1 - P_TH / pcmax)
        rate = F_cat * 2 * math.pi * (s * 1e-3) ** 2 * max(0.0, math.log(pcmax / P_TH))
        ex[f"sigma_{int(s)}m"] = {"Pc_max": r3(pcmax), "risk_removed_frac": round(frac, 3),
                                  "alerts_per_yr": r3(rate)}
    # numerical check of the risk-removal fraction by Monte Carlo for sigma = 10 m
    rng = np.random.default_rng(9)
    s = 10.0
    d = np.sqrt(rng.uniform(0, (8 * s) ** 2, 2_000_000))   # uniform over a disc of radius 8s
    pc = HBR ** 2 / (2 * s * s) * np.exp(-d * d / (2 * s * s))
    frac_mc = float(pc[pc > P_TH].sum() / pc.sum())
    # threshold giving 90 % risk reduction (ESSB 5.3.3.3b): Pth = 0.1 Pcmax
    # tracked collision expectation without avoidance (cross-section (sqrt a + sqrt A)^2)
    sigma_eff = (math.sqrt(A_TUMBLE) + math.sqrt(A_CAT_MEAN)) ** 2
    lam_tracked = S_CAT_513 * V_REL * YEAR * sigma_eff * 1e-6
    return {
        "flux_catalogued_per_km2_yr": round(F_cat, 2),
        "collision_rate_HBR0p5_per_yr": r3(lam_hbr05), "collision_rate_HBR1p0_per_yr": r3(lam_hbr10),
        "alert_rate_max_HBR0p5_per_yr": r3(nmax05), "alert_rate_max_HBR1p0_per_yr": r3(nmax10),
        "alerts_2yr_HBR0p5": r3(2 * nmax05), "alerts_2yr_HBR1p0": r3(2 * nmax10),
        "sigma_at_max_alert_rate_HBR0p5_m": round(s_star05, 1),
        "sigma_at_max_alert_rate_HBR1p0_m": round(s_star10, 1),
        "sigma_limit_no_alert_HBR0p5_m": round(s_lim05, 1),
        "examples_HBR0p5": ex,
        "check_risk_removed_sigma10_closed_form": ex["sigma_10m"]["risk_removed_frac"],
        "check_risk_removed_sigma10_monte_carlo": round(frac_mc, 3),
        "sigma_eff_tracked_m2": round(sigma_eff, 2),
        "tracked_collision_rate_no_CA_per_yr": r3(lam_tracked),
        "tracked_collisions_2yr_no_CA": r3(2 * lam_tracked),
    }


# ------------------------------------------------------------------ C3 CAM
def cw_alongtrack(dv, t, n):
    """Along-track displacement (m) t s after a tangential impulse dv (CW, circular)."""
    return (dv / n) * (4 * np.sin(n * t) - 3 * n * t)


def c3():
    a = RE + H0
    n = math.sqrt(MU / a ** 3)
    T = 2 * math.pi / n
    dv_unit = CAM_ALLOC / N_CAM_ALLOC
    out = {"orbit_period_s": round(T, 1), "mean_motion_rad_s": r3(n, 5),
           "dv_per_CAM_allocation_m_s": round(dv_unit, 3)}
    for k in (1, 2, 3):
        t = k * T
        dv500 = 500.0 / abs(float(cw_alongtrack(1.0, t, n)))
        out[f"dv_for_500m_{k}orbit_mm_s"] = round(1e3 * dv500, 1)
        out[f"dv_for_500m_{k}orbit_linear_mm_s"] = round(1e3 * 500.0 / (3 * t), 1)
    for lead_h in (6.0, 12.0, 24.0, 48.0):
        t = lead_h * 3600
        out[f"alongtrack_km_dv0p1_lead{int(lead_h)}h"] = round(abs(float(cw_alongtrack(dv_unit, t, n))) / 1e3, 2)
    out["radial_amplitude_dv0p1_m"] = round(4 * dv_unit / n, 1)   # max of 2dv/n (1-cos)
    t_burn = M_WET * dv_unit / F_N1                   # iodine: 0.1 m/s at 0.80 mN
    out["burn_time_dv0p1_iodine_s"] = round(t_burn, 0)
    out["burn_time_dv0p1_iodine_min"] = round(t_burn / 60, 1)
    out["burn_arc_dv0p1_iodine_deg"] = round(360 * t_burn / T, 1)
    out["former_burn_time_dv0p1_BOL_s"] = round(M_WET_FORMER * dv_unit / F_BOL, 2)
    out["former_burn_time_dv0p1_EOL_s"] = round((M_WET_FORMER - 0.145) * dv_unit / F_EOL, 2)
    out["former_thrust_EOL_N"] = round(F_EOL, 3)
    # ESSB 5.3.3.3j: warning 12 h before TCA; assessment within 4 h. The impulse acts, on
    # average, half-way through the arc, so half the burn time is counted.
    t_assess, t_wait, t_heat, t_margin = 4.0, GAP_MAX_MIN / 60, WARMUP_MIN / 60, 0.5
    lead = 12.0 - (t_assess + t_wait + t_heat + t_burn / 2 / 3600 + t_margin)
    lead_former = 12.0 - (t_assess + t_wait + PREHEAT_MIN_FORMER / 60 + t_margin)
    out["former_timeline_12h_lead_left_h"] = round(lead_former, 2)
    out["timeline_12h_lead_left_h"] = round(lead, 2)
    out["timeline_12h_alongtrack_km_dv0p1"] = round(abs(float(cw_alongtrack(dv_unit, lead * 3600, n))) / 1e3, 2)
    # dv to reach 1 km along track with that lead
    out["timeline_12h_dv_for_1km_mm_s"] = round(1e3 * 1000.0 / abs(float(cw_alongtrack(1.0, lead * 3600, n))), 1)
    # ESA missed-CAM estimate (slide 37): N_missed = N_alerts * P(tC)
    tC = 12.0 + t_assess + t_wait + t_heat + t_burn / 2 / 3600   # unstaffed half-day + chain [A]
    out["missed_cam_tC_h"] = round(tC, 2)
    out["missed_cam_P_fraction_ESA_example"] = 0.10
    return out


# ------------------------------------------------------------------ C4 untracked flux
def c4():
    life_mean = base.lifetime_circular(H0, B, 1.0)
    life_min = base.lifetime_circular(H0, B, SOLMIN)
    disp_mean = base.lifetime_eccentric(H0, 390e3, B, 1.0)
    disp_min = base.lifetime_eccentric(H0, 390e3, B, SOLMIN)
    B6 = 1.0 / (CD * AM_6U_ESA)
    T6 = base.lifetime_circular(H0, B6, 1.0)
    flux = {}
    for m in M_6U_ASSUMED:
        A6 = AM_6U_ESA * m
        flux[f"m{int(m)}kg"] = PC_6U_ESA_513 / (A6 * T6)
    F_eff = flux["m10kg"]                                 # m^-2 yr^-1
    # second route: DISCOS ratio of >1 cm objects to catalogued objects times catalogue flux
    ratio = (N_GT10 + N_1_10) / N_CATALOGUED
    F_ratio = S_CAT_513 * ratio * V_REL * YEAR * 1e-6     # per m2 per yr
    S1cm = F_eff * 1e6 / (V_REL * YEAR)                   # km^-3
    lam = F_eff * A_TUMBLE                                # per yr
    def pc(t):
        return 1 - math.exp(-lam * t)
    out = {
        "B_6U_ESA_kg_m2": round(B6, 1), "lifetime_6U_513_mean_yr": round(T6, 2),
        "flux_eff_per_m2_yr_by_6U_mass": {k: r3(v) for k, v in flux.items()},
        "flux_eff_nominal_per_m2_yr": r3(F_eff),
        "check_DISCOS_ratio": round(ratio, 1), "check_flux_DISCOS_ratio_per_m2_yr": r3(F_ratio),
        "S_1cm_equiv_km3": r3(S1cm), "ESSB_5333b_threshold_km3": 1e-7,
        "impact_rate_1cm_per_yr_A0p214": r3(lam),
        "Pc_ops_2yr": r3(pc(2.0)),
        "Pc_postEOL_natural_mean": r3(pc(life_mean)), "Pc_postEOL_natural_solmin": r3(pc(life_min)),
        "Pc_postEOL_disposal_mean": r3(pc(disp_mean)), "Pc_postEOL_disposal_solmin": r3(pc(disp_min)),
        "lifetimes_used_yr": [round(life_mean, 2), round(life_min, 2), round(disp_mean, 2), round(disp_min, 2)],
        "check_area_independence_EOSAT1_vs_6U_mass_ratio": round(M_DRY / 10.0, 2),
        "check_Pc_EOSAT1_by_mass_scaling_from_ESA_curve": r3(PC_6U_ESA_513 * M_DRY / 10.0 * (A_TUMBLE / (M_DRY / (CD * B)))),
        "ratio_untracked_to_tracked_rate": None,  # filled in main
    }
    return out


# ------------------------------------------------------------------ C5 shells crossed
def band_density(h_km):
    for lo, hi, s, _ in S_BANDS:
        if lo <= h_km < hi:
            return s
    return S_LOW_ASSUMED


EDGES = np.arange(100.0, 905.0, 5.0)
S_EDGES = np.array([band_density(h + 2.5) for h in EDGES[:-1]])
A_EDGES = np.array([A_STARLINK if 450.0 <= h + 2.5 < 500.0 else A_CAT_MEAN for h in EDGES[:-1]])
SIG_EDGES = (math.sqrt(A_TUMBLE) + np.sqrt(A_EDGES)) ** 2 * 1e-6      # km2, (sqrt a + sqrt A)^2


def residence(a, e):
    """Fraction of time in each 5 km altitude bin for an orbit (a [m], e)."""
    r = RE + EDGES * 1e3
    if e < 1e-6:
        f = np.zeros(len(EDGES) - 1)
        i = np.searchsorted(EDGES, (a - RE) / 1e3) - 1
        if 0 <= i < len(f):
            f[i] = 1.0
        return f
    x = np.clip((1 - r / a) / e, -1, 1)
    E = np.arccos(x)
    cdf = (E - e * np.sin(E)) / np.pi
    return np.diff(cdf)


def decay_traj(ha_m, hp_m, scale):
    ra, rp = RE + ha_m, RE + hp_m
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)

    def f(t, y):
        a, e = max(y[0], RE + 50e3), min(max(y[1], 0.0), 0.5)
        da, de = base._avg_rates(a, e, B, scale)
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (RE + base.H_STOP)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, 300 * YEAR), [a0, max(e0, 0.0)], events=hit, rtol=1e-7,
                    atol=[1.0, 1e-9], max_step=2 * 86400.0, dense_output=True)
    return sol


def exposure(ha_m, hp_m, scale, n=4000):
    sol = decay_traj(ha_m, hp_m, scale)
    tend = sol.t_events[0][0]
    ts = np.linspace(0, tend, n)
    w = np.zeros(len(EDGES) - 1)
    for i in range(n - 1):
        tm = 0.5 * (ts[i] + ts[i + 1])
        a, e = sol.sol(tm)
        w += residence(a, max(e, 0.0)) * (ts[i + 1] - ts[i])
    w /= YEAR                                   # years spent in each bin
    dense = (EDGES[:-1] >= 450) & (EDGES[:-1] < 500)
    return (tend / YEAR, w, float(w[dense].sum()), float((w * S_EDGES).sum()),
            float((w * S_EDGES * SIG_EDGES)[dense].sum()), float((w * S_EDGES * SIG_EDGES).sum()))


def c5():
    out = {}
    for label, (ha, hp) in {"natural": (H0, H0), "disposal": (H0, 390e3)}.items():
        for sname, sc in (("mean", 1.0), ("solmin", SOLMIN)):
            L, w, t_dense, s_int, ss_dense, ss_all = exposure(ha, hp, sc)
            lam = ss_all * V_REL * YEAR                    # expected collisions without avoidance
            lam_d = ss_dense * V_REL * YEAR                # of which in the 450-500 km shells
            out[f"{label}_{sname}"] = {
                "lifetime_yr": round(L, 2), "years_in_450_500km": round(t_dense, 2),
                "integral_S_dt_km3_yr": r3(s_int),
                "expected_collisions_no_CA": r3(lam),
                "expected_collisions_no_CA_in_450_500": r3(lam_d),
                "upper_bound_CAMs_imposed_on_others_Pth1e-4": r3(lam_d / (math.e * P_TH)),
            }
    return out


def problems():
    a = RE + H0; n = math.sqrt(MU / a ** 3)
    F = S_CAT_513 * V_REL * YEAR
    out = {"P1_linear_km": round(3 * 0.1 * 86400 / 1e3, 2),
           "P1_cw_km": round(abs(float(cw_alongtrack(0.1, 86400.0, n))) / 1e3, 2),
           "P4_day_km": round(3 * 0.05 * 86400 / 1e3, 1), "P4_rev_km": round(3 * 0.05 * 2 * math.pi / n / 1e3, 2)}
    pcm = 1.0 / (2 * 30.0 ** 2)
    out["P6_Pcmax"] = r3(pcm); out["P6_alerts"] = r3(F * 2 * math.pi * 0.030 ** 2 * math.log(pcm / 1e-4))
    out["P6_eta"] = round(1 - 1e-4 / pcm, 2)
    pcm9 = 0.25 / (2 * 15.0 ** 2)
    out["P9_Pcmax"] = r3(pcm9); out["P9_Pth"] = r3(0.1 * pcm9)
    out["P9_alerts"] = r3(F * 2 * math.pi * 0.015 ** 2 * math.log(10))
    sig = (math.sqrt(A_TUMBLE) + math.sqrt(A_STARLINK)) ** 2
    out["P10_sigma_eff_m2"] = round(sig, 2)
    out["P10_ratio"] = round(2.7e-7 * sig / (S_CAT_513 * (math.sqrt(A_TUMBLE) + math.sqrt(A_CAT_MEAN)) ** 2), 1)
    life_min = base.lifetime_circular(H0, B, SOLMIN)
    for m in M_6U_ASSUMED:
        F6 = PC_6U_ESA_513 / (AM_6U_ESA * m * base.lifetime_circular(H0, 1 / (CD * AM_6U_ESA), 1.0))
        out[f"WE93_natural_solmin_Pc_m6U_{int(m)}"] = r3(1 - math.exp(-F6 * A_TUMBLE * life_min))
    m_sph = 2700.0 * 4 / 3 * math.pi * 0.005 ** 3
    out["al_sphere_1cm_g"] = round(m_sph * 1e3, 2)
    out["al_sphere_1cm_KE_kJ_10kms"] = round(0.5 * m_sph * 1e8 / 1e3, 1)
    return out


def main():
    res = {"P": problems(), "C1": c1(), "C2": c2(), "C3": c3(), "C4": c4(), "C5": c5()}
    res["C3"]["missed_cam_N_2yr_HBR1p0"] = res["C2"]["alerts_2yr_HBR1p0"]
    res["C3"]["missed_cam_expected_HBR1p0"] = r3(res["C2"]["alerts_2yr_HBR1p0"] * 0.10)
    res["C4"]["ratio_untracked_to_tracked_rate"] = round(
        res["C4"]["impact_rate_1cm_per_yr_A0p214"] / res["C2"]["tracked_collision_rate_no_CA_per_yr"], 1)
    out = {"script": "ch09_collision.py", "results": res}
    with open(HERE / "ch09_collision.out.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
