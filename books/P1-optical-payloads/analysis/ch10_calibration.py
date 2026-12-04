#!/usr/bin/env python3
"""P1 Chapter 10 -- Calibration: analysis.

  A  Calibration equation coefficients at the nominal dwell (radiance per DN,
     saturation radiance vs IOCCG-13 Lhigh).
  B  Dark-frame statistics: lines needed for 1 e- DSNU knowledge; what the
     simulator's 15 s dark phase delivers; COM-011 Step 4 acceptance limits
     against the expected dark noise; dark signal over the readiness band.
  C  Lamp flat field: lines needed for a stated PRNU knowledge.
  D  COM-011 Step 8 linearity set over a bright desert site: well fill at
     1, 2 and 4 ms and the longest unsaturated integration time.
  E  Lunar calibration geometry (pixels on the Moon, scan rate for square
     sampling at 244 Hz, scan time).
  F  Trend detection with monthly lunar views.
  G  Pre-flight uncertainty budget (RSS) and vicarious match-up statistics.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import ch09_instrument as M

HERE = Path(__file__).resolve().parent
OUT: dict = {}
G_DN = M.GAIN_E_PER_DN

# ---------------------------------------------------------------- A
A = {}
for b in M.BANDS:
    S = M.electrons(M.LTYP[b], b)
    k = M.LTYP[b] / (S / G_DN)                    # W m-2 um-1 sr-1 per DN
    L_sat = M.LTYP[b] * M.FULL_WELL_E / S
    A[str(b)] = dict(signal_e=S, signal_dn=S / G_DN, radiance_per_dn=k, L_sat=L_sat,
                     Lhigh=M.LHIGH[b], L_sat_over_Lhigh=L_sat / M.LHIGH[b],
                     L_sat_over_Ltyp=L_sat / M.LTYP[b])
OUT["A"] = A

# ---------------------------------------------------------------- B
t = M.T_INT_S
dark_e = M.DARK_E_S * t
sig_dark_e = math.sqrt(M.READ_E ** 2 + dark_e + M.Q_NOISE_E ** 2)
n_1e = sig_dark_e ** 2 / 1.0 ** 2
CAL_DURATION_S = 30.0          # payload_basic.py calibration_duration_s (15 s per phase)
lines_phase = CAL_DURATION_S / 2 * M.LINE_RATE_CFG
knowledge_phase = sig_dark_e / math.sqrt(lines_phase)
# COM-011 Step 4 limits: mean < 100 DN, std < 10 DN
STD_LIMIT_DN = 10.0
# Dark signal versus temperature: ASSUMPTION doubling every 7 K (payload_basic.py
# comment: "roughly doubles every 6-8 K")
T_DOUBLE = 7.0
dark_hi = M.DARK_E_S * 2 ** (5.0 / T_DOUBLE) * t     # +5 K edge of readiness band
dark_uncooled = M.DARK_E_S * 2 ** ((11.5 + 15.0) / T_DOUBLE) * t
B = dict(dark_e_per_line=dark_e, sigma_dark_e=sig_dark_e, sigma_dark_dn=sig_dark_e / G_DN,
         lines_for_1e=n_1e, lines_per_15s=lines_phase, knowledge_15s_e=knowledge_phase,
         knowledge_15s_dn=knowledge_phase / G_DN,
         std_limit_dn=STD_LIMIT_DN, std_limit_e=STD_LIMIT_DN * G_DN,
         std_limit_over_expected=STD_LIMIT_DN / (sig_dark_e / G_DN),
         dark_e_at_plus5K=dark_hi, dark_e_uncooled_11p5C=dark_uncooled,
         dark_slope_pct_per_K=100 * (2 ** (1 / T_DOUBLE) - 1),
         shot_noise_uncooled_e=math.sqrt(dark_uncooled),
         # proposed acceptance: temporal std within 20 % of the PTC read-noise
         # value, judged with the sampling uncertainty of the std estimate
         std_estimate_rel_unc_2048=1 / math.sqrt(2 * (2048 - 1)))
OUT["B"] = B

# ---------------------------------------------------------------- C
LAMP_FILL = 0.5                 # ASSUMPTION: lamp level set to half full well
S_l = LAMP_FILL * M.FULL_WELL_E
rel_per_line = math.sqrt(S_l + M.READ_E ** 2 + M.Q_NOISE_E ** 2) / S_l
C = dict(lamp_signal_e=S_l, rel_noise_per_line=rel_per_line,
         lines_for_0p1pct=(rel_per_line / 1e-3) ** 2,
         lines_for_0p02pct=(rel_per_line / 2e-4) ** 2,
         rel_knowledge_15s=rel_per_line / math.sqrt(lines_phase))
OUT["C"] = C

# ---------------------------------------------------------------- D
RHO_DESERT = 0.40               # ASSUMPTION: bright desert TOA reflectance (all bands, flat)
D = {"rho": RHO_DESERT, "cases": {}}
for sza in (30.0, 45.0):        # ASSUMPTION: solar zenith range at the site overpass
    mu = math.cos(math.radians(sza))
    rows = {}
    for b in M.BANDS:
        L = RHO_DESERT * M.planck_solar_irradiance(b) * mu / math.pi
        fills = {f"{tt:.1f} ms": M.electrons(L, b, tt * 1e-3) / M.FULL_WELL_E for tt in (1.0, 2.0, 4.0)}
        S_per_ms = M.electrons(L, b, 1e-3)
        t90 = 0.9 * M.FULL_WELL_E / S_per_ms
        rows[str(b)] = dict(L=L, L_over_Ltyp=L / M.LTYP[b], fills=fills, t_max_90pct_ms=t90,
                            nd_trans_for_4ms=min(1.0, 0.9 * M.FULL_WELL_E / (S_per_ms * 4.0)))
    D["cases"][f"sza {sza:.0f}"] = rows
# proposed replacement linearity set (0.35 / 0.7 / 1.4 ms): worst-case fill at sza 30
D["proposed_set_ms"] = [0.35, 0.7, 1.4]
D["proposed_max_fill"] = max(r["fills_tmp"] if False else M.electrons(r["L"], int(b), 1.4e-3) / M.FULL_WELL_E
                             for b, r in D["cases"]["sza 30"].items())
D["proposed_min_fill_035"] = min(M.electrons(r["L"], int(b), 0.35e-3) / M.FULL_WELL_E
                                 for b, r in D["cases"]["sza 30"].items())
OUT["D"] = D

# ---------------------------------------------------------------- E
R_MOON = 1737.4                 # km, mean radius (IAU)
D_MOON = 384400.0               # km, mean Earth-Moon distance
ang_diam = 2 * math.asin(R_MOON / D_MOON)
ifov = M.PITCH_M / M.F_M
px_across = ang_diam / ifov
scan_rate = ifov * M.LINE_RATE_CFG
E = dict(ang_diam_deg=math.degrees(ang_diam), ang_diam_mrad=ang_diam * 1e3,
         px_across=px_across, px_on_disc=math.pi / 4 * px_across ** 2,
         scan_rate_deg_s=math.degrees(scan_rate), scan_time_s=px_across / M.LINE_RATE_CFG,
         band_offset_s=30 / M.LINE_RATE_CFG,   # Chapter 8 line spacing 30 px
         ang_diam_range_deg=[math.degrees(2 * math.asin(R_MOON / (D_MOON + M.RE_KM + M.ALT_KM))),
                             math.degrees(2 * math.asin(R_MOON / (D_MOON - M.RE_KM - M.ALT_KM)))])
OUT["E"] = E

# ---------------------------------------------------------------- F
def slope_sigma(sig1, n_per_year, years):
    n = int(round(n_per_year * years))
    ts = [i / n_per_year for i in range(n)]
    tm = sum(ts) / n
    sxx = sum((x - tm) ** 2 for x in ts)
    return sig1 / math.sqrt(sxx)

F = {"drift_pct_per_yr": 0.5, "cases": {}}
for sig1 in (0.5, 1.0, 2.0):     # ASSUMPTION: per-view repeatability, %
    months = None
    for m in range(3, 121):
        if 0.5 / slope_sigma(sig1, 12, m / 12) >= 2.0:
            months = m
            break
    F["cases"][str(sig1)] = dict(sigma_view_pct=sig1, months_to_2sigma=months,
                                 slope_sigma_3yr=slope_sigma(sig1, 12, 3.0))
OUT["F"] = F

# ---------------------------------------------------------------- G
# Pre-flight absolute budget: ASSUMED component values (1 sigma, %), stated in the text
PREFLIGHT = {
    "Sphere radiance (transfer from the standard)": 1.5,
    "Sphere spatial and angular non-uniformity": 0.5,
    "Non-linearity residual": 0.3,
    "Spectral response knowledge (band-integrated)": 0.5,
    "Temperature sensitivity residual": 0.3,
    "Stray light in the set-up": 0.4,
    "Polarisation (sphere output, instrument sensitivity)": 0.3,
    "Repeatability (noise, mean of many lines)": 0.1,
}
rss = math.sqrt(sum(v ** 2 for v in PREFLIGHT.values()))
largest = max(PREFLIGHT, key=PREFLIGHT.get)
rss_wo = math.sqrt(rss ** 2 - PREFLIGHT[largest] ** 2)
REVISIT_D = 9.39                # H5 simulation mean revisit at the equator
P_CLEAR = 0.30                  # ASSUMPTION: probability of a clear, glint-free, valid match-up
vic = {}
for sig_single in (3.0, 5.0):    # ASSUMPTION: per-match-up uncertainty of the gain estimate, %
    n_req = (sig_single / 0.5) ** 2
    per_year_one_site = 365.25 / REVISIT_D * P_CLEAR
    vic[str(sig_single)] = dict(n_req=n_req, per_year_one_site=per_year_one_site,
                                years_one_site=n_req / per_year_one_site,
                                years_four_sites=n_req / (4 * per_year_one_site),
                                gain_unc_after_3yr_one_site=sig_single / math.sqrt(3 * per_year_one_site))
G = dict(preflight=PREFLIGHT, rss=rss, largest=largest, rss_without_largest=rss_wo,
         target_preflight=2.0, target_vicarious=0.5, vicarious=vic, revisit_d=REVISIT_D, p_clear=P_CLEAR)
OUT["G"] = G

(HERE / "ch10_calibration.json").write_text(json.dumps(OUT, indent=2), encoding="utf-8")

for b, a in A.items():
    print(f"A {b}: S {a['signal_e']:.0f} e- = {a['signal_dn']:.0f} DN; K {a['radiance_per_dn']:.4f} per DN; L_sat {a['L_sat']:.1f} = {a['L_sat_over_Ltyp']:.2f} Ltyp = {a['L_sat_over_Lhigh']:.2f} Lhigh")
print(f"B dark {B['dark_e_per_line']:.2f} e-/line; sigma {B['sigma_dark_e']:.2f} e- = {B['sigma_dark_dn']:.2f} DN; lines for 1 e- {B['lines_for_1e']:.0f}; "
      f"15 s = {B['lines_per_15s']:.0f} lines -> {B['knowledge_15s_e']:.3f} e- ({B['knowledge_15s_dn']:.3f} DN)")
print(f"  COM-011 std limit 10 DN = {B['std_limit_e']:.1f} e- = {B['std_limit_over_expected']:.2f} x expected; dark at +5 K {B['dark_e_at_plus5K']:.2f} e-; "
      f"uncooled {B['dark_e_uncooled_11p5C']:.1f} e- (shot {B['shot_noise_uncooled_e']:.2f}); slope {B['dark_slope_pct_per_K']:.1f} %/K; std est rel unc (2048) {B['std_estimate_rel_unc_2048']:.4f}")
print(f"C lamp {C['lamp_signal_e']:.0f} e-; per line {100*C['rel_noise_per_line']:.3f} %; lines for 0.1 % {C['lines_for_0p1pct']:.1f}, 0.02 % {C['lines_for_0p02pct']:.0f}; 15 s -> {100*C['rel_knowledge_15s']:.4f} %")
for k, rows in D["cases"].items():
    for b, r in rows.items():
        f = r["fills"]
        print(f"D {k} {b}: L {r['L']:.1f} ({r['L_over_Ltyp']:.2f} Ltyp); fill 1/2/4 ms {f['1.0 ms']:.2f}/{f['2.0 ms']:.2f}/{f['4.0 ms']:.2f}; t90 {r['t_max_90pct_ms']:.2f} ms; ND for 4 ms {r['nd_trans_for_4ms']:.3f}")
print(f"E Moon {E['ang_diam_deg']:.3f} deg ({E['ang_diam_mrad']:.2f} mrad) range {E['ang_diam_range_deg'][0]:.3f}-{E['ang_diam_range_deg'][1]:.3f}; {E['px_across']:.0f} px across, {E['px_on_disc']:.0f} px on disc; scan {E['scan_rate_deg_s']:.3f} deg/s for {E['scan_time_s']:.2f} s")
for k, c in F["cases"].items():
    print(f"F sigma {k} %: months to 2-sigma detection of 0.5 %/yr {c['months_to_2sigma']}; slope sigma after 3 yr {c['slope_sigma_3yr']:.3f} %/yr")
print(f"G pre-flight RSS {rss:.2f} % (largest {largest} {PREFLIGHT[largest]} %; without it {rss_wo:.2f} %)")
for k, v in vic.items():
    print(f"  vicarious sigma {k} %: N {v['n_req']:.0f}; {v['per_year_one_site']:.1f}/yr one site -> {v['years_one_site']:.1f} yr (4 sites {v['years_four_sites']:.1f} yr); after 3 yr one site {v['gain_unc_after_3yr_one_site']:.2f} %")
print(f"D proposed set {D['proposed_set_ms']} ms: max fill at 1.4 ms {D['proposed_max_fill']:.3f}; min fill at 0.35 ms {D['proposed_min_fill_035']:.3f}; E band offset {E['band_offset_s']:.3f} s")
CHK = dict(dark_dn=B["dark_e_per_line"] / G_DN,
           ocean_rho443_sza30=math.pi * M.LTYP[443] / (M.planck_solar_irradiance(443) * math.cos(math.radians(30))),
           moon_frac_of_line=E["px_across"] / M.N_PX, budget_arith_sum=sum(PREFLIGHT.values()),
           read_noise_limit_ratio=B["std_limit_e"] / M.READ_E)
OUT["CHK"] = CHK
(HERE / "ch10_calibration.json").write_text(json.dumps(OUT, indent=2), encoding="utf-8")
print("CHK " + "; ".join(f"{k} {v:.3f}" for k, v in CHK.items()))
