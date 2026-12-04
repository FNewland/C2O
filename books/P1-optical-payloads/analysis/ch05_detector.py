#!/usr/bin/env python3
"""P1 Chapter 5 -- Detectors: every computed number in the chapter.

Blocks (each prints its results and stores them in ch05_detector.json):
  D1  Silicon absorption depth and the QE limit of a collection depth d.
  D2  Noise budget at the IOCCG typical radiance (WE 5.1), reproducing H3.
  D3  Photon-transfer (EMVA 1288) recovery of K, sigma_d and eta from a
      synthetic data set generated with the X-04 model.
  D4  Dark signal against temperature (WE 5.2): doubling temperature,
      physics cross-check, cooled vs uncooled noise, cooler power needed.
  D5  Time-delay integration (WE 5.4): stages for SNR 100 at 865 nm,
      synchronisation slip, Earth-rotation drift.
  D6  CCD charge-transfer efficiency for a 8192-pixel register.
  D7  End-of-life dark current from displacement damage (WE 5.3).
  D8  Readout: pixel rates, quantisation step and noise.
  D9  Pixel-size comparison with HawkEye (problem 7).

Inputs: sim/configs/eosat1/ (payload, tcs, orbit, mission), EOSAT1_EXTENSIONS.md
(X-02, X-04, X-05, X-07), books/D3 NUMBERS_ch08 (displacement damage),
PVEDU-SI (silicon absorption), EMBERGER2024 (damage rate).  Stdlib + numpy + yaml.
Run: python3 books/P1-optical-payloads/analysis/ch05_detector.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


payload = load("subsystems/payload.yaml")
tcs = load("subsystems/tcs.yaml")
orbit = load("orbit.yaml")
mission = load("mission.yaml")
base = json.load(open(HERE / "00_baseline_check.json", encoding="utf-8"))

H = 6.62607015e-34
C = 2.99792458e8
KB_EV = 8.617333262e-5
Q_E = 1.602176634e-19

N_PX = int(payload["pixels_across_track"])
PITCH = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
BITS = int(payload["bits_per_pixel"])
LINE_RATE = float(payload["line_rate_hz"])
BANDS = list(mission["payload"]["bands"])
T_SET = float(payload["fpa_cooler_target_c"])
COOLER_W = float(payload["fpa_cooler_power_w"])

# Extensions X-02, X-04, X-05 and the IOCCG-13 Table 4.1 inputs (as 00_baseline_check)
FNUM = 2.8
TAU = {443: 0.65, 560: 0.72, 665: 0.72, 865: 0.70}
QE = {443: 0.45, 560: 0.60, 665: 0.58, 865: 0.30}
RN = 25.0
FW = 40000.0
DARK_REF = 200.0          # e-/s at -15 C
BW = {443: 20.0, 560: 35.0, 665: 30.0, 865: 40.0}
LTYP = {443: 70.2, 560: 33.9, 665: 16.0, 865: 4.5}
T_INT = 1.0 / LINE_RATE   # X-07 nominal dwell

R = {}

# ---------------------------------------------------------------- D1
# Green & Keevers (1995) via PVEducation, 300 K: wavelength nm -> alpha cm^-1
SI_ALPHA = {400: 9.52e4, 440: 3.11e4, 450: 2.55e4, 500: 1.11e4, 550: 6.39e3, 560: 5.78e3,
            600: 4.14e3, 650: 2.81e3, 660: 2.58e3, 670: 2.38e3, 700: 1.90e3, 750: 1.30e3,
            800: 8.50e2, 850: 5.35e2, 860: 4.80e2, 870: 4.32e2, 900: 3.06e2, 950: 1.57e2,
            1000: 6.40e1}


def alpha_si(lam_nm):
    xs = np.array(sorted(SI_ALPHA))
    ys = np.log(np.array([SI_ALPHA[x] for x in xs]))
    return float(np.exp(np.interp(lam_nm, xs, ys)))


d1 = {}
for b in BANDS:
    a = alpha_si(b)
    depth_um = 1e4 / a
    lim = {str(d): 1 - math.exp(-d * 1e-4 * a) for d in (5, 10, 15, 40)}
    # collection depth implied by the X-04 QE with (1-R)*fill = 0.9 [ASSUMPTION]
    d_impl = -math.log(1 - QE[b] / 0.9) * depth_um
    d1[str(b)] = dict(alpha_cm=a, depth_um=depth_um, qe_limit=lim, implied_depth_um=d_impl,
                      qe_5um_with_0p9=0.9 * lim["5"])
R["D1"] = d1

# ---------------------------------------------------------------- D2


def electrons(L, b, t):
    Lb = L * BW[b] * 1e-3
    D = F / FNUM
    E = Lb * TAU[b] * (math.pi * D**2 / 4) * (PITCH / F) ** 2 / PITCH**2
    return E * PITCH**2 * t * b * 1e-9 / (H * C) * QE[b]


QSTEP = FW / 2**BITS
QN = QSTEP / math.sqrt(12)
d2 = {}
for b in BANDS:
    S = electrons(LTYP[b], b, T_INT)
    dark = DARK_REF * T_INT
    var = dict(shot=S, dark=dark, read=RN**2, quant=QN**2)
    tot = sum(var.values())
    snr = S / math.sqrt(tot)
    assert abs(snr - base["H3"]["bands"][str(b)]["snr_full"]) < 1e-9
    assert abs(S - base["H3"]["bands"][str(b)]["signal_e"]) < 1e-6
    d2[str(b)] = dict(signal_e=S, noise_e=math.sqrt(tot), snr=snr, shot_limit=math.sqrt(S),
                      share={k: v / tot for k, v in var.items()},
                      photons=S / QE[b], well_fill=S / FW)
R["D2"] = dict(t_int_ms=T_INT * 1e3, qstep_e_per_dn=QSTEP, qnoise_e=QN, dark_e=DARK_REF * T_INT,
               bands=d2)

# ---------------------------------------------------------------- D3  photon transfer
rng = np.random.default_rng(1288)
K_TRUE = 2**BITS / FW            # DN per electron
ETA = QE[560]
SIG_D_E = math.sqrt(RN**2 + DARK_REF * T_INT)
OFFSET_DN = 100.0
npx = 20000
mu_p = np.concatenate([[0.0], np.geomspace(20.0, 1.25 * FW / ETA, 59)])
means, vars_ = [], []
for mp in mu_p:
    frames = []
    for _ in range(2):
        e = rng.poisson(ETA * mp, npx).astype(float) + rng.normal(0, SIG_D_E, npx)
        e = np.minimum(e, FW)                                   # full well
        dn = np.floor(OFFSET_DN + K_TRUE * e + 0.5)
        dn = np.clip(dn, 0, 2**BITS - 1)
        frames.append(dn)
    m = 0.5 * (frames[0].mean() + frames[1].mean())
    v = 0.5 * np.var(frames[0] - frames[1])
    means.append(m)
    vars_.append(v)
means = np.array(means)
vars_ = np.array(vars_)
mu_y = means - means[0]
var_y = vars_ - vars_[0]
sat_idx = int(np.argmax(vars_))
fit = (mu_y > 0) & (mu_y < 0.7 * mu_y[sat_idx])
K_est, c0 = np.polyfit(mu_y[fit], var_y[fit], 1)
sig_d_dn = math.sqrt(max(vars_[0] - 1 / 12, 0))
eta_est = np.polyfit(mu_p[fit], mu_y[fit], 1)[0] / K_est
R["D3"] = dict(K_true=K_TRUE, K_est=float(K_est), K_err_pct=float((K_est / K_TRUE - 1) * 100),
               sigma_d_true_e=SIG_D_E, sigma_d_est_e=float(sig_d_dn / K_est),
               eta_true=ETA, eta_est=float(eta_est), sat_index=sat_idx,
               mu_p=mu_p.tolist(), mean_dn=means.tolist(), var_dn=vars_.tolist(),
               fit_mask=fit.tolist(), offset_dn=OFFSET_DN)

# ---------------------------------------------------------------- D4  dark vs temperature
TD = 7.0                                                     # ASSUMPTION doubling temperature, K


def dark_rate(Tc):
    return DARK_REF * 2 ** ((Tc - T_SET) / TD)


def td_physics(Tk, eg=1.12, diffusion=False):
    """Doubling temperature from the generation (n_i) or diffusion (n_i^2) law."""
    if diffusion:
        s = 3.0 / Tk + eg / (KB_EV * Tk**2)
    else:
        s = 1.5 / Tk + eg / (2 * KB_EV * Tk**2)
    return math.log(2) / s


env = tcs["fpa_envelope"]
T_UNCOOLED = 11.5            # manual 06 sec. 6.1 resting state; tcs.yaml measured 11.43 C
T_IMG_MAX = float(env["imaging_max_c"])
ready_lo = T_SET - env["ready_band_below_k"]
ready_hi = min(T_SET + env["ready_band_above_k"], T_IMG_MAX)
d4 = dict(Td_assumed=TD,
          Td_generation_258K=td_physics(273.15 + T_SET),
          Td_generation_285K=td_physics(273.15 + T_UNCOOLED),
          Td_diffusion_258K=td_physics(273.15 + T_SET, diffusion=True),
          ready_band_c=[ready_lo, ready_hi], imaging_max_c=T_IMG_MAX,
          uncooled_c=T_UNCOOLED)
cases = {}
S865 = R["D2"]["bands"]["865"]["signal_e"]
for name, Tc in (("setpoint", T_SET), ("ready_low", ready_lo), ("ready_high", ready_hi),
                 ("imaging_max", T_IMG_MAX), ("uncooled", T_UNCOOLED), ("setpoint_min", -20.0),
                 ("setpoint_max", 0.0)):
    rate = dark_rate(Tc)
    de = rate * T_INT
    snr865 = S865 / math.sqrt(S865 + de + RN**2 + QN**2)
    cases[name] = dict(T_c=Tc, dark_e_s=rate, dark_e=de, dark_shot_e=math.sqrt(de),
                       dark_shot_over_read=math.sqrt(de) / RN, snr865=snr865,
                       slope_e_per_K=de * math.log(2) / TD,
                       slope_pct_of_865_per_K=de * math.log(2) / TD / S865 * 100)
d4["cases"] = cases
# temperature at which dark shot noise equals read noise at the nominal dwell
d4["T_dark_eq_read_c"] = T_SET + TD * math.log2(RN**2 / (DARK_REF * T_INT))
# integration time at which dark shot noise equals read noise at -15 C and uncooled
d4["t_dark_eq_read_s_setpoint"] = RN**2 / dark_rate(T_SET)
d4["t_dark_eq_read_s_uncooled"] = RN**2 / dark_rate(T_UNCOOLED)

# Cooler input power needed, using the simulator's own model (tcs_basic._fpa_achievable_lift_k):
#   UA*L + q_load = eta_c * P * (Th - L)/L,  UA = C/tau of the FPA zone
fpa_zone = next(z for z in tcs["zones"] if z["name"] == "fpa")
UA = float(fpa_zone["capacitance_j_per_c"]) / float(fpa_zone["time_constant_s"])
CARNOT_FRAC = float(tcs["fpa_cooler_carnot_fraction"])
Q_IMG = float(tcs["fpa_imaging_load_w"])
T_SINK = 12.0                # internal sink the tcs.yaml derivation uses


def cooler_power(Tset_c, sink_c=T_SINK, q=Q_IMG):
    L = sink_c - Tset_c
    th = sink_c + 273.15
    return (UA * L + q) * L / (CARNOT_FRAC * (th - L))


def lift_with_power(P, sink_c=T_SINK, q=Q_IMG):
    th = sink_c + 273.15
    ep = CARNOT_FRAC * P
    b = q + ep
    return (math.sqrt(b * b + 4 * UA * ep * th) - b) / (2 * UA)


d4["cooler"] = dict(UA_W_per_K=UA, carnot_fraction=CARNOT_FRAC, q_imaging_W=Q_IMG, sink_c=T_SINK,
                    config_power_W=COOLER_W,
                    lift_at_config_power_K=lift_with_power(COOLER_W),
                    floor_at_config_power_c=T_SINK - lift_with_power(COOLER_W),
                    power_W={str(t): cooler_power(t) for t in (-20, -15, -10, -8, -5, 0)},
                    heat_lift_W_at_m15=UA * (T_SINK - T_SET) + Q_IMG,
                    cop_needed_at_config_power=(UA * (T_SINK - T_SET)) / COOLER_W,
                    carnot_cop_m15=(273.15 + T_SET) / (T_SINK - T_SET))
d4["offset_change_5K_e"] = {k: dark_rate(Tc) * (2 ** (5 / TD) - 1) * T_INT for k, Tc in (("setpoint", T_SET), ("uncooled", T_UNCOOLED))}
d4["offset_change_5K_pct_865"] = {k: v / S865 * 100 for k, v in d4["offset_change_5K_e"].items()}
d4["cooler"]["margin_at_default_K"] = T_SET - d4["cooler"]["floor_at_config_power_c"]
d4["ratio_uncooled_setpoint"] = dark_rate(T_UNCOOLED) / dark_rate(T_SET)
R["D4"] = d4

# ---------------------------------------------------------------- D5  TDI
S1 = S865
target = 100.0


def snr_tdi(M, S=S1, digital=False):
    if digital:
        return M * S / math.sqrt(M * (S + RN**2 + QN**2 + DARK_REF * T_INT))
    return M * S / math.sqrt(M * S + M * DARK_REF * T_INT + RN**2 + QN**2)


M_ccd = next(M for M in range(1, 200) if snr_tdi(M) >= target)
M_dig = next(M for M in range(1, 200) if snr_tdi(M, digital=True) >= target)
v_match = base["H2"]["line_rate_matched_hz"]
slip_per_stage = abs(1 - v_match / LINE_RATE)          # px of image motion error per transfer
inc = math.radians(float(orbit["inclination_deg"]))
v_rot = 2 * math.pi * float(orbit["earth_radius_km"]) * 1e3 / 86164.0905
gsd = base["H1"]["gsd_m"]
# Cross-track component of Earth-surface velocity at the equator relative to the track
psi = math.radians(base["H5"]["groundtrack_angle_deg"])  # track angle from the equator (rotating Earth)
v_cross = v_rot * abs(math.sin(psi))
d5 = dict(snr_M1=snr_tdi(1), snr_M1_matches_H3=abs(snr_tdi(1) - base["H3"]["bands"]["865"]["snr_full"]) < 1e-9,
          M_ccd=M_ccd, snr_at_M_ccd=snr_tdi(M_ccd), M_digital=M_dig, snr_at_M_digital=snr_tdi(M_dig, digital=True),
          snr_by_M={str(M): [snr_tdi(M), snr_tdi(M, digital=True)] for M in (1, 2, 4, 5, 8, 16, 32)},
          slip_per_stage_px=slip_per_stage,
          v_cross_m_s=v_cross)
for M in (M_ccd, M_dig, 16):
    slip = M * slip_per_stage
    d5[f"slip_total_px_M{M}"] = slip
    d5[f"mtf_slip_M{M}"] = math.sin(math.pi * slip * 0.5) / (math.pi * slip * 0.5)
    d5[f"cross_drift_px_M{M}"] = v_cross * M * T_INT / gsd
d5["shot_limit_M32"] = math.sqrt(32 * S1)
R["D5"] = d5

# ---------------------------------------------------------------- D6  CTE
d6 = {}
for n in (8192, 4096, 2048):
    d6[str(n)] = dict(cte_for_1pct=0.99 ** (1 / n), cti_for_1pct=1 - 0.99 ** (1 / n))
for cti in (1e-6, 1e-5, 1e-4):
    d6[f"loss_8192_cti_{cti:g}"] = 1 - (1 - cti) ** 8192
    d6[f"loss_4096_cti_{cti:g}"] = 1 - (1 - cti) ** 4096
R["D6"] = d6

# ---------------------------------------------------------------- D7  EOL dark current
PHI10_3Y = 4.63e9            # D3 NUMBERS 8-17, 10 MeV-eq proton fluence, 3 yr, 2.5 mm Al sphere
NIEL_P10 = 0.00962           # MeV cm2/g, Si, 10 MeV protons (D3, ECSS-E-HB-10-12A)
NIEL_N1 = 2.04e-3            # ASSUMPTION: 1 MeV neutron NIEL in Si (95 MeV mb normalisation)
ALPHA_DMG = 8.2e-17          # A/cm at 20 C, EMBERGER2024 (cold irradiation)
ALPHA_DMG_ALT = 1.11e-16     # A/cm at 20 C, Segneri et al. as quoted in EMBERGER2024
DEPL_UM = 3.0                # ASSUMPTION: depleted depth of a pixel
ddd = PHI10_3Y * NIEL_P10
phi_n = ddd / NIEL_N1
V = (PITCH * 1e2) ** 2 * DEPL_UM * 1e-4
dI20 = ALPHA_DMG * phi_n * V / Q_E
d7 = dict(ddd_si_MeV_g=ddd, phi_eq_n_cm2=phi_n, pixel_volume_cm3=V,
          dI_20C_e_s=dI20, dI_20C_e_s_alt=ALPHA_DMG_ALT * phi_n * V / Q_E)
for name, Tc in (("setpoint", T_SET), ("uncooled", T_UNCOOLED)):
    f = 2 ** ((Tc - 20.0) / TD)
    d7[name] = dict(T_c=Tc, dI_e_s=dI20 * f, dI_alt_e_s=d7["dI_20C_e_s_alt"] * f,
                    eol_dark_e_s=dark_rate(Tc) + dI20 * f,
                    eol_growth_factor=(dark_rate(Tc) + dI20 * f) / dark_rate(Tc),
                    eol_dark_e=(dark_rate(Tc) + dI20 * f) * T_INT)
R["D7"] = d7

# ---------------------------------------------------------------- D8  readout
d8 = dict(pixel_rate_per_band_MHz=N_PX * LINE_RATE / 1e6,
          pixel_rate_total_MHz=N_PX * LINE_RATE * len(BANDS) / 1e6,
          bit_rate_Mbps=N_PX * LINE_RATE * len(BANDS) * BITS / 1e6,
          qstep_e=QSTEP, qnoise_e=QN, read_noise_dn=RN / QSTEP,
          dyn_range_ratio=FW / RN, dyn_range_db=20 * math.log10(FW / RN),
          adc_steps=2**BITS,
          pixel_time_ns_per_port_4ports=1e9 / (N_PX * LINE_RATE / 4))
R["D8"] = d8

# ---------------------------------------------------------------- D9  HawkEye pixel
R["D9"] = dict(signal_ratio_10um_vs_5p5um=(10.0 / 5.5) ** 2)

# ---------------------------------------------------------------- report
print(f"D1 absorption depth um: " + ", ".join(f"{b}: {d1[str(b)]['depth_um']:.2f}" for b in BANDS))
for b in BANDS:
    x = d1[str(b)]
    print(f"   {b}: alpha {x['alpha_cm']:.3g} /cm, QE limit d=5/10/15/40 um: "
          + "/".join(f"{x['qe_limit'][k]:.3f}" for k in ('5', '10', '15', '40'))
          + f", implied depth {x['implied_depth_um']:.1f} um")
for b in BANDS:
    x = d2[str(b)]
    print(f"D2 {b}: S {x['signal_e']:.0f} e-, photons {x['photons']:.0f}, noise {x['noise_e']:.1f}, SNR {x['snr']:.1f} (shot {x['shot_limit']:.1f}),"
          f" shares shot {x['share']['shot']*100:.1f}% read {x['share']['read']*100:.1f}% quant {x['share']['quant']*100:.2f}% dark {x['share']['dark']*100:.3f}%, fill {x['well_fill']*100:.1f}%")
print(f"   qstep {QSTEP:.2f} e/DN, qnoise {QN:.2f} e, dark {DARK_REF*T_INT:.3f} e")
x = R["D3"]
print(f"D3 PTC: K true {x['K_true']:.4f} est {x['K_est']:.4f} DN/e ({x['K_err_pct']:+.2f}%), sigma_d true {x['sigma_d_true_e']:.2f} est {x['sigma_d_est_e']:.2f} e, eta true {x['eta_true']:.3f} est {x['eta_est']:.3f}")
x = R["D4"]
print(f"D4 Td assumed {TD} K; generation law {x['Td_generation_258K']:.2f} K at 258 K, {x['Td_generation_285K']:.2f} K at 285 K; diffusion {x['Td_diffusion_258K']:.2f} K")
for k, c in x["cases"].items():
    print(f"   {k:12s} T {c['T_c']:+6.1f} C: dark {c['dark_e_s']:8.1f} e/s = {c['dark_e']:6.2f} e, shot {c['dark_shot_e']:.2f} e ({c['dark_shot_over_read']:.3f} of read), SNR865 {c['snr865']:.2f}, slope {c['slope_e_per_K']:.3f} e/K ({c['slope_pct_of_865_per_K']:.4f} %/K)")
print(f"   dark shot = read at {x['T_dark_eq_read_c']:.1f} C (4.1 ms); at -15 C needs t = {x['t_dark_eq_read_s_setpoint']:.2f} s; uncooled {x['t_dark_eq_read_s_uncooled']:.3f} s")
c = x["cooler"]
print(f"   cooler UA {c['UA_W_per_K']:.3f} W/K, heat lift at -15 {c['heat_lift_W_at_m15']:.2f} W, power needed: " + ", ".join(f"{k} C {v:.2f} W" for k, v in c["power_W"].items()))
print(f"   offset change for 5 K: " + json.dumps({k: round(v, 3) for k, v in x['offset_change_5K_e'].items()}) + " e; % of 865: " + json.dumps({k: round(v, 3) for k, v in x['offset_change_5K_pct_865'].items()}) + f"; margin {c['margin_at_default_K']:.2f} K; ratio {x['ratio_uncooled_setpoint']:.2f}")
print(f"   lift at 15 W {c['lift_at_config_power_K']:.2f} K -> floor {c['floor_at_config_power_c']:.2f} C; Carnot COP {c['carnot_cop_m15']:.2f}")
x = R["D5"]
print(f"D5 TDI: M=1 SNR {x['snr_M1']:.2f}; CCD M={x['M_ccd']} SNR {x['snr_at_M_ccd']:.1f}; digital M={x['M_digital']} SNR {x['snr_at_M_digital']:.1f}; slip/stage {x['slip_per_stage_px']:.3f} px; v_cross {x['v_cross_m_s']:.1f} m/s")
for M in (x['M_ccd'], x['M_digital'], 16):
    print(f"   M={M}: slip {x[f'slip_total_px_M{M}']:.3f} px MTF {x[f'mtf_slip_M{M}']:.3f}; cross drift {x[f'cross_drift_px_M{M}']:.3f} px")
print("   SNR by M (ccd, digital): " + "; ".join(f"{k}: {v[0]:.1f}/{v[1]:.1f}" for k, v in x["snr_by_M"].items()))
print(f"   shot limit M=32 {x['shot_limit_M32']:.1f}; QE 5 um x0.9 at 865 {d1['865']['qe_5um_with_0p9']:.3f}")
print("D6 " + json.dumps(R["D6"]))
x = R["D7"]
print(f"D7 DDD {x['ddd_si_MeV_g']:.3e} MeV/g, phi_n {x['phi_eq_n_cm2']:.3e}, V {x['pixel_volume_cm3']:.3e} cm3, dI(20C) {x['dI_20C_e_s']:.0f} e/s (alt {x['dI_20C_e_s_alt']:.0f})")
for k in ("setpoint", "uncooled"):
    y = x[k]
    print(f"   {k}: dI {y['dI_e_s']:.1f} e/s (alt {y['dI_alt_e_s']:.1f}), EOL dark {y['eol_dark_e_s']:.0f} e/s x{y['eol_growth_factor']:.2f}, {y['eol_dark_e']:.2f} e per dwell")
print("D8 " + json.dumps({k: round(v, 4) for k, v in R["D8"].items()}))
print(f"D9 signal ratio {R['D9']['signal_ratio_10um_vs_5p5um']:.3f}")

with open(HERE / "ch05_detector.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=1)
