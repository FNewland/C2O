#!/usr/bin/env python3
"""S1 Chapter 2 -- launch and deployer environments for EOSAT-1.

WE 2.1 quasi-static interface forces (E-02) and comparison with the EXOpod rail clamp force
WE 2.2 g_rms of the SpaceX MPE (segment by segment), GEVS spectra, EOSAT-1 envelope (E-03)
WE 2.3 sine crossover frequency against a shaker stroke [ASSUMPTION 25 mm p-p]
WE 2.4 interface shock SRS (E-05): slopes, pseudo-velocity, value at the imager mode
Problems 1, 2, 3, 5, 7, 8.
Run: python3 books/S1-spacecraft-structures/analysis/ch02_environments.py
"""
from __future__ import annotations

import math

import numpy as np

from _s1common import G0, load, node_masses, save

prop = load("subsystems/prop.yaml")
m_wet = float(prop["sc_dry_mass_kg"]) + float(prop["propellant_mass_kg"])
res: dict = {}


def seg_integral(f1, p1, f2, p2):
    n = math.log(p2 / p1) / math.log(f2 / f1)
    if abs(n + 1) < 1e-12:
        return p1 * f1 * math.log(f2 / f1), n
    return p1 * f1 / (n + 1) * ((f2 / f1) ** (n + 1) - 1), n


def grms(f, p):
    return math.sqrt(sum(seg_integral(f[i], p[i], f[i + 1], p[i + 1])[0] for i in range(len(f) - 1)))


def slope_profile(f0, p0, segs):
    f, p = [f0], [p0]
    for f_end, db_oct, level in segs:
        if level is not None:
            f.append(f_end); p.append(level)
        else:
            n = db_oct / (10 * math.log10(2))
            f.append(f_end); p.append(p[-1] * (f_end / f[-2]) ** n)
    return f, p


def asd_at(fq, f, p):
    return np.exp(np.interp(np.log(fq), np.log(f), np.log(p)))


# ------------------------------------------------------------- WE 2.1
n_ax, n_lat = 10.0, 17.0
F_ax = m_wet * n_ax * G0
F_lat = m_wet * n_lat * G0
clamp_min, clamp_max = 1431.0, 4365.0   # EXOpod Nova UM §4.2.1, 6U rail clamping force
res["WE2_1"] = {"m_wet": m_wet, "F_axial_N": F_ax, "F_lateral_N": F_lat,
                "F_lat_over_clamp_min": F_lat / clamp_min, "F_lat_over_clamp_max": F_lat / clamp_max,
                "F_axial_design_yield_N": 1.65 * F_ax, "F_lateral_design_yield_N": 1.65 * F_lat,
                "F_lat_check_hand_N": 12.4 * 17 * 9.80665}

# ------------------------------------------------------------- WE 2.2
spx_f = [20, 50, 700, 800, 925, 2000]
spx_p = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]       # RPUG v11 Table 4-6
segs = []
for i in range(len(spx_f) - 1):
    I, n = seg_integral(spx_f[i], spx_p[i], spx_f[i + 1], spx_p[i + 1])
    segs.append({"f1": spx_f[i], "f2": spx_f[i + 1], "p1": spx_p[i], "p2": spx_p[i + 1],
                 "slope_loglog": n, "dB_per_oct": n * 10 * math.log10(2), "area_g2": I})
g_spx = grms(spx_f, spx_p)
fq = np.geomspace(20, 2000, 200001)
g_spx_num = math.sqrt(np.trapezoid(asd_at(fq, spx_f, spx_p), fq))
# naive linear interpolation in linear ASD (common spreadsheet error)
fl = np.linspace(20, 2000, 200001)
g_spx_lin = math.sqrt(np.trapezoid(np.interp(fl, spx_f, spx_p), fl))
wm_f, wm_p = [20.0, 80.0, 500.0, 2000.0], [0.010047545726038321, 0.04, 0.04, 0.010047545726038321]  # GEVS Table 2.4-4 workmanship; plateau exactly 0.04 g2/Hz 80-500 Hz, +/-3 dB/oct from it, as tools/testlevels (review 2026-12-03; the slopes were previously built from 20 Hz, which tilted the plateau to 0.0398-0.0400)
q_f, q_p = [20.0, 50.0, 800.0, 2000.0], [0.025761024207539975, 0.16, 0.16, 0.025761024207539975]  # GEVS Table 2.4-3 qualification; plateau exactly 0.16, +/-6 dB/oct from it, as tools/testlevels (review 2026-12-03)
a_f, a_p = [20.0, 50.0, 800.0, 2000.0], [0.012880512103769988, 0.08, 0.08, 0.012880512103769988]  # GEVS Table 2.4-3 acceptance; plateau exactly 0.08, +/-6 dB/oct from it, as tools/testlevels (review 2026-12-03)
env = np.maximum(2 * asd_at(fq, spx_f, spx_p), asd_at(fq, wm_f, wm_p))
g_env = math.sqrt(np.trapezoid(env, fq))
# n = -2 hand check of the 925-2000 Hz segment
res_n2_check = 0.03 * 925 * (1 - 925 / 2000)
# where does each spectrum govern the envelope
gov_wm = asd_at(fq, wm_f, wm_p) > 2 * asd_at(fq, spx_f, spx_p)
edges = fq[np.where(np.diff(gov_wm.astype(int)) != 0)[0]]
res["WE2_2"] = {
    "spx_segments": segs, "spx_grms": g_spx, "spx_grms_numeric": g_spx_num,
    "spx_grms_linear_interp_error": g_spx_lin, "spx_lin_error_pct": 100 * (g_spx_lin - g_spx) / g_spx,
    "spx_area_total_g2": sum(sg["area_g2"] for sg in segs), "spx_plus3dB": math.sqrt(2) * g_spx,
    "wm_breakpoints": list(zip(wm_f, wm_p)), "wm_grms": grms(wm_f, wm_p),
    "gevs_qual_grms": grms(q_f, q_p), "gevs_acc_grms": grms(a_f, a_p),
    "gevs_qual_over_acc": grms(q_f, q_p) / grms(a_f, a_p),
    "env_grms": g_env, "env_wm_governs_crossings_Hz": edges.round(1).tolist(),
    "env_quadrature_bound": math.hypot(math.sqrt(2) * g_spx, grms(wm_f, wm_p)),
    "seg5_n_minus2_check_g2": res_n2_check,
    "seg5_check_diff_pct": 100 * (segs[4]["area_g2"] - res_n2_check) / segs[4]["area_g2"],
}
# dB conversions used in text
res["dB"] = {"3dB_ratio": 10 ** 0.3, "6dB_ratio": 10 ** 0.6, "3dB_grms_ratio": 10 ** 0.15}

# ------------------------------------------------------------- WE 2.3 sine crossover
stroke_pp = 0.025   # [ASSUMPTION] shaker stroke 25 mm peak-to-peak
d = stroke_pp / 2
out = {}
for lab, a_g in (("axial_1.4g", 1.4), ("lateral_1.5g", 1.5)):
    a = a_g * G0
    fc = math.sqrt(a / d) / (2 * math.pi)
    d5 = a / (2 * math.pi * 5.0) ** 2
    v5 = a / (2 * math.pi * 5.0)
    out[lab] = {"fc_Hz": fc, "disp_peak_5Hz_mm": 1000 * d5, "disp_pp_5Hz_mm": 2000 * d5,
                "vel_peak_5Hz_m_s": v5, "disp_peak_100Hz_mm": 1000 * a / (2 * math.pi * 100) ** 2}
res["WE2_3"] = out
res["survey_0.25g_disp_peak_5Hz_mm"] = 1000 * 0.25 * G0 / (2 * math.pi * 5.0) ** 2
# Problem 3: 1.5 g at 5 Hz vs 25.4 mm p-p stroke
a = 1.5 * G0
res["P3"] = {"disp_pp_mm": 2000 * a / (2 * math.pi * 5) ** 2, "stroke_pp_mm": 25.4,
             "fc_Hz": math.sqrt(a / 0.0127) / (2 * math.pi)}

# ------------------------------------------------------------- WE 2.4 shock
srs_f = [100, 1000, 10000]
srs_a = [30, 1000, 1000]          # E-05, RPUG Table 4-5, Q = 10
n_srs = math.log(srs_a[1] / srs_a[0]) / math.log(srs_f[1] / srs_f[0])
dbo = 20 * math.log10(srs_a[1] / srs_a[0]) / math.log2(srs_f[1] / srs_f[0])
pv = {f: srs * G0 / (2 * math.pi * f) for f, srs in ((100, 30), (1000, 1000), (10000, 1000))}
a300 = srs_a[0] * (300 / 100) ** n_srs
m_img = node_masses()["payload"]
g_rand3 = 41.2                     # NUMBERS H5.3
res["WE2_4"] = {"loglog_slope": n_srs, "dB_per_oct": dbo,
                "pseudo_velocity_m_s": pv, "srs_at_300Hz_g": a300,
                "ratio_shock_to_random3sigma": a300 / g_rand3,
                "imager_equiv_force_shock_N": m_img * a300 * G0,
                "imager_equiv_force_random3s_N": m_img * g_rand3 * G0,
                "srs_disp_at_100Hz_mm": 1000 * 30 * G0 / (2 * math.pi * 100) ** 2}

# ------------------------------------------------------------- Problems
# P1: GEVS qual vs acc -> exactly 3 dB
res["P1"] = {"qual": grms(q_f, q_p), "acc": grms(a_f, a_p),
             "ratio_dB": 20 * math.log10(grms(q_f, q_p) / grms(a_f, a_p))}
# P2: 0.02 flat 20-1000, -6 dB/oct to 2000
p2f = [20, 1000, 2000]
p2p = [0.02, 0.02, 0.02 * (2000 / 1000) ** (-6 / (10 * math.log10(2)))]
g_exact = grms(p2f, p2p)
g_lin = math.sqrt(0.02 * 980 + 0.5 * (p2p[1] + p2p[2]) * 1000)
res["P2"] = {"asd_2000": p2p[2], "grms_exact": g_exact, "grms_linear": g_lin,
             "error_pct": 100 * (g_lin - g_exact) / g_exact}
# P5: OASPL 139.3 dB -> p_rms
res["P5_p_rms_Pa"] = 20e-6 * 10 ** (139.3 / 20)
# P7: 0.04 flat 20-2000
g7 = math.sqrt(0.04 * 1980)
env7 = np.maximum(2 * 0.04 * np.ones_like(fq), asd_at(fq, wm_f, wm_p))
g7env = math.sqrt(np.trapezoid(env7, fq))
res["P7"] = {"mpe_grms": g7, "mpe3dB": math.sqrt(2) * g7, "env_grms": g7env,
             "change_vs_eosat_pct": 100 * (g7env - g_env) / g_env}
# P8: separation velocity from spring energy [ASSUMPTION 7.0 J, 85 % to the spacecraft]
E_s, eta = 7.0, 0.85
res["P8"] = {"E_J": E_s, "eta": eta, "v_m_s": math.sqrt(2 * eta * E_s / m_wet)}

if __name__ == "__main__":
    save("ch02_environments", res)
    w1 = res["WE2_1"]
    print(f"WE2.1 F_ax {w1['F_axial_N']:.1f} N, F_lat {w1['F_lateral_N']:.1f} N; lat/clamp {w1['F_lat_over_clamp_min']:.2f}/{w1['F_lat_over_clamp_max']:.2f}; design yield {w1['F_axial_design_yield_N']:.0f}/{w1['F_lateral_design_yield_N']:.0f}")
    w2 = res["WE2_2"]
    for s in w2["spx_segments"]:
        print(f"   {s['f1']}-{s['f2']} Hz slope {s['slope_loglog']:.4f} ({s['dB_per_oct']:.2f} dB/oct) area {s['area_g2']:.4f} g2")
    print(f"WE2.2 SPX {w2['spx_grms']:.4f} (num {w2['spx_grms_numeric']:.4f}, lin-interp {w2['spx_grms_linear_interp_error']:.4f}, {w2['spx_lin_error_pct']:.2f} %, area {w2['spx_area_total_g2']:.4f}); +3dB {w2['spx_plus3dB']:.3f}; WM {w2['wm_grms']:.3f}; GEVS q/a {w2['gevs_qual_grms']:.3f}/{w2['gevs_acc_grms']:.3f}; env {w2['env_grms']:.3f}; wm governs edges {w2['env_wm_governs_crossings_Hz']}; quad {w2['env_quadrature_bound']:.2f}")
    print("n=-2 check", round(w2["seg5_n_minus2_check_g2"], 3), round(w2["seg5_check_diff_pct"], 3), "survey disp", round(res["survey_0.25g_disp_peak_5Hz_mm"], 3))
    print("WE2.3", {k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in res['WE2_3'].items()}, "P3", {k: round(v, 2) for k, v in res['P3'].items()})
    w4 = res["WE2_4"]
    print(f"WE2.4 slope {w4['loglog_slope']:.4f} ({w4['dB_per_oct']:.2f} dB/oct); PV {{{', '.join(f'{k}: {v:.3f}' for k, v in w4['pseudo_velocity_m_s'].items())}}}; SRS(300) {w4['srs_at_300Hz_g']:.1f} g; ratio {w4['ratio_shock_to_random3sigma']:.2f}; F shock {w4['imager_equiv_force_shock_N']:.0f} N vs random {w4['imager_equiv_force_random3s_N']:.0f} N; disp100 {w4['srs_disp_at_100Hz_mm']:.3f} mm")
    print("P1", res["P1"]); print("P2", res["P2"]); print("P5", round(res["P5_p_rms_Pa"], 1)); print("P7", res["P7"]); print("P8", res["P8"])
