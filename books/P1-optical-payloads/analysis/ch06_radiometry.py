#!/usr/bin/env python3
"""P1 Chapter 6 -- Radiometry and the signal chain: every computed number.

Blocks:
  R1  Etendue per pixel, unit conversions (WE 6.1), photon flux at 865 nm.
  R2  Signal electrons by two routes and the hand check (WE 6.2); reproduces H3.
  R3  SNR full resolution, 300 m, 1 km, at 4.098 ms and at the 2.0 ms default
      (WE 6.3, WE 6.4); NEdL; 2x2 binned NEdL against IOCCG-1.
  R4  Saturation: Lmax well fill, saturation radiance against IOCCG-13 Lhigh,
      dwell that puts Lmax(443) at 90 % of full well (WE 6.5).
  R5  Transmittance budget behind X-05.
  R6  ADC gain choices.
  R7  SNR against solar zenith (cos-scaling model) and the SZA where
      SNR_1km(865) falls below the IOCCG spec (problem 5).
  R8  Radiometric uncertainty budget (1 sigma, RSS).

Inputs as in 00_baseline_check.py; IOCCG-13 Table 4.1 (Ltyp, Lmax, Lhigh, SNR-spec);
IOCCG-1 sec. 5.1.3 (NEdL targets); PACE-SDT (units cross-check).
Run: python3 books/P1-optical-payloads/analysis/ch06_radiometry.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
base = json.load(open(HERE / "00_baseline_check.json", encoding="utf-8"))
payload = yaml.safe_load(open(CFG / "subsystems/payload.yaml", encoding="utf-8"))

H = 6.62607015e-34
C = 2.99792458e8
PITCH = float(payload["pixel_pitch_um"]) * 1e-6
F = float(payload["focal_length_mm"]) * 1e-3
BITS = int(payload["bits_per_pixel"])
LINE_RATE = float(payload["line_rate_hz"])
T_INT = 1 / LINE_RATE
T_DEF = 2.0e-3
FNUM = 2.8
TAU = {443: 0.65, 560: 0.72, 665: 0.72, 865: 0.70}
QE = {443: 0.45, 560: 0.60, 665: 0.58, 865: 0.30}
RN, FW, DARK = 25.0, 40000.0, 200.0
BW = {443: 20.0, 560: 35.0, 665: 30.0, 865: 40.0}
LTYP = {443: 70.2, 560: 33.9, 665: 16.0, 865: 4.5}
LMAX = {443: 664.0, 560: 643.0, 665: 536.0, 865: 333.0}
LHIGH = {443: 101.0, 560: 52.0, 665: 38.0, 865: 16.0}     # IOCCG-13 Table 4.1
LMIN = {443: 42.0, 560: 19.0, 665: 10.0, 865: 2.2}
SPEC = {443: 1000, 560: 1000, 665: 1000, 865: 600}
BANDS = [443, 560, 665, 865]
GSD = base["H1"]["gsd_m"]
QSTEP = FW / 2**BITS
QN = QSTEP / math.sqrt(12)
R = {}

# ---------------------------------------------------------------- R1
D = F / FNUM
A_ap = math.pi * D**2 / 4
omega_px = (PITCH / F) ** 2
etendue = A_ap * omega_px
etendue_img = PITCH**2 * math.pi / (4 * FNUM**2)       # image-side, paraxial
L865_band = LTYP[865] * BW[865] * 1e-3
phot_rate_865 = L865_band * TAU[865] * etendue * 865e-9 / (H * C)
R["R1"] = dict(D_mm=D * 1e3, A_ap_m2=A_ap, omega_px_sr=omega_px, etendue_m2sr=etendue,
               etendue_image_m2sr=etendue_img,
               Ltyp443_mW_cm2_um_sr=LTYP[443] * 0.1,
               Ltyp865_mW_cm2_um_sr=LTYP[865] * 0.1,
               photon_rate_865_per_s=phot_rate_865,
               photon_rate_865_at_aperture_per_s=phot_rate_865 / TAU[865],
               photons_865_per_dwell_detected=phot_rate_865 * T_INT * QE[865])

# ---------------------------------------------------------------- R2


def electrons(L, b, t, exact=False, fnum=FNUM):
    Lb = L * BW[b] * 1e-3
    if exact:
        E = math.pi * Lb * TAU[b] / (1 + 4 * fnum**2)
    else:
        Dd = F / fnum
        E = Lb * TAU[b] * (math.pi * Dd**2 / 4) * omega_px / PITCH**2
    return E * PITCH**2 * t * b * 1e-9 / (H * C) * QE[b]


def snr(S, t):
    return S / math.sqrt(S + DARK * t + RN**2 + QN**2)


r2 = {}
for b in BANDS:
    S = electrons(LTYP[b], b, T_INT)
    Se = electrons(LTYP[b], b, T_INT, exact=True)
    assert abs(S - base["H3"]["bands"][str(b)]["signal_e"]) < 1e-6
    E_img = LTYP[b] * BW[b] * 1e-3 * TAU[b] * math.pi / (4 * FNUM**2)
    r2[str(b)] = dict(signal_e=S, signal_exact_e=Se, cone_ratio=Se / S, E_image_W_m2=E_img,
                      responsivity_e_per_L=S / LTYP[b])
# hand calculation at 443 nm, written out step by step
Lb = 70.2 * 20e-3
step = dict(L_band=Lb, cone=math.pi / (4 * 2.8**2), E=Lb * math.pi / (4 * 2.8**2) * 0.65)
step["P_pixel_W"] = step["E"] * (5.5e-6) ** 2
step["photons"] = step["P_pixel_W"] * T_INT * 443e-9 / (H * C)
step["electrons"] = step["photons"] * 0.45
step["photon_energy_J"] = H * C / 443e-9
r2["hand_443"] = step
r2["resp_ratio_560_443"] = r2["560"]["responsivity_e_per_L"] / r2["443"]["responsivity_e_per_L"]
r2["cone_ratio_formula"] = 4 * FNUM**2 / (1 + 4 * FNUM**2)
R["R2"] = r2

# ---------------------------------------------------------------- R3
n300 = (300 / GSD) ** 2
n1k = (1000 / GSD) ** 2
r3 = {}
for b in BANDS:
    S = r2[str(b)]["signal_e"]
    S2 = electrons(LTYP[b], b, T_DEF)
    s1 = snr(S, T_INT)
    s2 = snr(S2, T_DEF)
    # 2 x 2 binning in the ground segment: 4 samples, uncorrelated noise
    nedl = LTYP[b] / s1
    r3[str(b)] = dict(snr_full=s1, snr_300=s1 * math.sqrt(n300), snr_1km=s1 * math.sqrt(n1k),
                      snr_full_2ms=s2, snr_300_2ms=s2 * math.sqrt(n300), snr_1km_2ms=s2 * math.sqrt(n1k),
                      gain_full_dwell=s1 / s2,
                      nedl_full=nedl, nedl_2x2=nedl / 2, nedl_300=nedl / math.sqrt(n300),
                      nedl_1km=nedl / math.sqrt(n1k),
                      spec=SPEC[b], margin_1km=s1 * math.sqrt(n1k) / SPEC[b],
                      n_for_spec=(SPEC[b] / s1) ** 2,
                      side_for_spec_m=GSD * SPEC[b] / s1)
    for k in ("snr_full", "snr_300", "snr_1km"):
        assert abs(r3[str(b)][k] - base["H3"]["bands"][str(b)][k.replace("snr_300", "snr_300m")]) < 1e-6
R["R3_extra"] = dict(sqrt_dwell_ratio=math.sqrt(T_INT / T_DEF),
                     smear_px_2ms=T_DEF * base["H2"]["line_rate_matched_hz"],
                     mtf_smear_2ms=math.sin(math.pi * 0.5 * T_DEF * base["H2"]["line_rate_matched_hz"]) / (math.pi * 0.5 * T_DEF * base["H2"]["line_rate_matched_hz"]),
                     margin_865_2ms=r3["865"]["snr_1km_2ms"] / SPEC[865])
R["R3"] = dict(n300=n300, n1k=n1k, sqrt_n300=math.sqrt(n300), sqrt_n1k=math.sqrt(n1k),
               nedl_ioccg1_vis=0.035, nedl_ioccg1_nir=0.025, nedl_ioccg1_min=0.05, bands=r3)

# ---------------------------------------------------------------- R4
r4 = {}
for b in BANDS:
    resp = r2[str(b)]["responsivity_e_per_L"]          # e- per (W m^-2 um^-1 sr^-1) at 4.098 ms
    Lsat = FW / resp
    fill_max = LMAX[b] * resp / FW
    t90 = 0.9 * FW / (LMAX[b] * resp / T_INT)
    S_t90 = electrons(LTYP[b], b, t90)
    r4[str(b)] = dict(L_sat=Lsat, L_sat_over_Ltyp=Lsat / LTYP[b], Lhigh=LHIGH[b],
                      L_sat_over_Lhigh=Lsat / LHIGH[b], Lmax_fill=fill_max,
                      Lhigh_fill=LHIGH[b] * resp / FW, Lmin_fill=LMIN[b] * resp / FW,
                      t_for_Lmax_90pct_ms=t90 * 1e3,
                      snr_full_at_t90=snr(S_t90, t90),
                      snr_1km_at_t90=snr(S_t90, t90) * math.sqrt(n1k))
R["R4"] = r4

# ---------------------------------------------------------------- R5 transmittance budget
N_SURF = 20                      # ~10 elements, 2 surfaces each (X-01)
R_AR = {443: 0.006, 560: 0.004, 665: 0.004, 865: 0.006}   # ASSUMPTION broadband VNIR AR per surface
T_INT_GLASS = {443: 0.90, 560: 0.97, 665: 0.98, 865: 0.98}  # ASSUMPTION internal transmittance, ~60 mm glass
T_FILT = {443: 0.82, 560: 0.85, 665: 0.85, 865: 0.83}       # ASSUMPTION strip-filter peak (in-band mean)
T_WIN = 0.99                                                 # ASSUMPTION detector cover window (AR both sides)
r5 = {}
for b in BANDS:
    ts = (1 - R_AR[b]) ** N_SURF
    tot = ts * T_INT_GLASS[b] * T_FILT[b] * T_WIN
    r5[str(b)] = dict(surfaces=ts, glass=T_INT_GLASS[b], filter=T_FILT[b], window=T_WIN,
                      total=tot, X05=TAU[b], diff_pct=(tot / TAU[b] - 1) * 100)
R["R5"] = r5

# ---------------------------------------------------------------- R6 ADC gain choices
r6 = {}
for name, g in (("full_well_mapped", QSTEP), ("read_noise_1DN", RN), ("read_noise_2DN", RN / 2)):
    r6[name] = dict(e_per_dn=g, max_e=g * (2**BITS - 1), qnoise_e=g / math.sqrt(12),
                    read_in_dn=RN / g, well_used=min(1.0, g * (2**BITS - 1) / FW),
                    snr865=r2["865"]["signal_e"] / math.sqrt(r2["865"]["signal_e"] + DARK * T_INT + RN**2 + g**2 / 12))
R["R6"] = r6

# ---------------------------------------------------------------- R7 SNR vs SZA
# Model: Ltyp refers to a reference geometry with solar zenith theta_ref; TOA
# radiance scales as cos(theta)/cos(theta_ref) [ASSUMPTION, first order; ignores
# the growth of Rayleigh path radiance at large zenith].
THETA_REF = 30.0                 # ASSUMPTION reference solar zenith for Ltyp
r7 = {"theta_ref_deg": THETA_REF, "curves": {}}
thetas = list(range(0, 86, 5))
for b in BANDS:
    cur = []
    for th in thetas:
        k = math.cos(math.radians(th)) / math.cos(math.radians(THETA_REF))
        S = electrons(LTYP[b] * k, b, T_INT)
        cur.append(snr(S, T_INT) * math.sqrt(n1k))
    r7["curves"][str(b)] = cur
r7["thetas"] = thetas


def sza_for(b, target, nagg=n1k):
    lo, hi = 0.0, 89.9
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        k = math.cos(math.radians(mid)) / math.cos(math.radians(THETA_REF))
        val = snr(electrons(LTYP[b] * k, b, T_INT), T_INT) * math.sqrt(nagg)
        if val > target:
            lo = mid
        else:
            hi = mid
    return lo


r7["sza_865_1km_spec"] = sza_for(865, SPEC[865])
r7["sza_443_1km_spec"] = sza_for(443, SPEC[443])
r7["sza_665_1km_spec"] = sza_for(665, SPEC[665])
# Latitude band over which SZA <= the 865 nm limit, constant local solar time 10.017 h
# (LTAN from Chapter 2; hour angle -29.75 deg; constant-LST approximation for a near-polar orbit)
HA = math.radians(-29.75)
lim = math.radians(r7["sza_865_1km_spec"])
bands_lat = {}
for name, dec in (("equinox", 0.0), ("june", 23.44), ("december", -23.44)):
    d = math.radians(dec)
    ok = [lat for lat in [x / 10 for x in range(-900, 901)]
          if math.sin(math.radians(lat)) * math.sin(d) + math.cos(math.radians(lat)) * math.cos(d) * math.cos(HA) >= math.cos(lim)]
    bands_lat[name] = [min(ok), max(ok)]
r7["lat_band_865_spec"] = bands_lat
R["R7"] = r7

# ---------------------------------------------------------------- R8 uncertainty budget (1 sigma, %)
budget = {
    "pre-flight absolute calibration (lamp/sphere transfer)": 2.0,   # MEISTER2011: pre-launch 2 %
    "calibration-source to flight transfer (vacuum, temperature)": 1.0,  # ASSUMPTION
    "on-orbit degradation tracking residual (lunar, lamp)": 1.5,      # ASSUMPTION
    "detector non-linearity residual": 0.5,                           # ASSUMPTION
    "stray light residual": 1.0,                                      # ASSUMPTION
    "polarisation sensitivity (1 % x DoLP 0.5, uncorrected)": 0.5,    # Ch. 8
    "spectral response knowledge (centre +/-0.5 nm)": 0.5,            # ASSUMPTION
    "dark and offset residual": 0.2,                                  # ASSUMPTION
    "noise at Ltyp, 1 km aggregate (865 nm)": 100.0 / (r3["865"]["snr_1km"]),
}
rss = math.sqrt(sum(v * v for v in budget.values()))
R["R8"] = dict(items=budget, rss_pct=rss, target_pct=5.0, margin_pct=5.0 - rss,
               dominant=max(budget, key=budget.get),
               dominant_share=max(budget.values()) ** 2 / rss**2)

# ---------------------------------------------------------------- report
x = R["R1"]
print(f"R1 D {x['D_mm']:.2f} mm, A {x['A_ap_m2']:.4e} m2, Omega {x['omega_px_sr']:.4e} sr, etendue {x['etendue_m2sr']:.4e} m2 sr (image side {x['etendue_image_m2sr']:.4e}); "
      f"Ltyp443 {x['Ltyp443_mW_cm2_um_sr']:.2f} mW/cm2/um/sr; 865 photon rate {x['photon_rate_865_per_s']:.4e}/s at detector ({x['photon_rate_865_at_aperture_per_s']:.4e} at aperture), {x['photons_865_per_dwell_detected']:.0f} e-/dwell")
for b in BANDS:
    y = r2[str(b)]
    print(f"R2 {b}: S {y['signal_e']:.0f}, exact {y['signal_exact_e']:.0f}, ratio {y['cone_ratio']:.4f}, E_img {y['E_image_W_m2']:.4f} W/m2, resp {y['responsivity_e_per_L']:.1f} e per L-unit")
h = r2["hand_443"]
print(f"   hand 443: Lband {h['L_band']:.3f} W/m2/sr, pi/4N2 {h['cone']:.5f}, E {h['E']:.5f} W/m2, P {h['P_pixel_W']:.4e} W, photons {h['photons']:.0f}, e- {h['electrons']:.0f}; formula ratio {r2['cone_ratio_formula']:.4f}")
print("R3x " + json.dumps(R["R3_extra"]) + f" photon E {h['photon_energy_J']:.4e} J, resp ratio {r2['resp_ratio_560_443']:.3f}")
print(f"R3 n300 {n300:.1f} (sqrt {math.sqrt(n300):.2f}), n1k {n1k:.1f} (sqrt {math.sqrt(n1k):.2f})")
for b in BANDS:
    y = r3[str(b)]
    print(f"   {b}: SNR {y['snr_full']:.1f}/{y['snr_300']:.0f}/{y['snr_1km']:.0f} | 2 ms {y['snr_full_2ms']:.1f}/{y['snr_300_2ms']:.0f}/{y['snr_1km_2ms']:.0f} (gain x{y['gain_full_dwell']:.3f}) | NEdL {y['nedl_full']:.3f}, 2x2 {y['nedl_2x2']:.3f}, 300 m {y['nedl_300']:.4f}, 1 km {y['nedl_1km']:.4f} | margin {y['margin_1km']:.2f}, n for spec {y['n_for_spec']:.0f} ({y['side_for_spec_m']:.0f} m)")
for b in BANDS:
    y = r4[str(b)]
    print(f"R4 {b}: Lsat {y['L_sat']:.1f} ({y['L_sat_over_Ltyp']:.2f} Ltyp, {y['L_sat_over_Lhigh']:.2f} Lhigh) | fill Lmin {y['Lmin_fill']:.3f} Lhigh {y['Lhigh_fill']:.3f} Lmax {y['Lmax_fill']:.2f} | t90 {y['t_for_Lmax_90pct_ms']:.3f} ms SNR {y['snr_full_at_t90']:.1f}, 1 km {y['snr_1km_at_t90']:.0f}")
for b in BANDS:
    y = r5[str(b)]
    print(f"R5 {b}: surfaces {y['surfaces']:.3f} x glass {y['glass']} x filter {y['filter']} x window {y['window']} = {y['total']:.3f} (X-05 {y['X05']}, {y['diff_pct']:+.1f} %)")
for k, y in r6.items():
    print(f"R6 {k}: {y['e_per_dn']:.2f} e/DN, max {y['max_e']:.0f} e, qnoise {y['qnoise_e']:.2f} e, read {y['read_in_dn']:.2f} DN, well used {y['well_used']:.2f}, SNR865 {y['snr865']:.2f}")
print(f"R7 theta_ref {THETA_REF}; SZA where 1 km SNR = spec: 865 {r7['sza_865_1km_spec']:.1f} deg, 443 {r7['sza_443_1km_spec']:.1f}, 665 {r7['sza_665_1km_spec']:.1f}")
print("   latitude band with SNR_1km(865) >= 600: " + json.dumps(r7["lat_band_865_spec"]))
print(f"R8 RSS {rss:.2f} % (target 5 %, margin {5-rss:.2f}); dominant {R['R8']['dominant']} share {R['R8']['dominant_share']*100:.0f} %")
for k, v in budget.items():
    print(f"   {v:5.2f}  {k}")

with open(HERE / "ch06_radiometry.json", "w", encoding="utf-8") as f:
    json.dump(R, f, indent=1)
