#!/usr/bin/env python3
"""V1 Chapter 9 -- mechanical test campaign: every number in the chapter.

    python3 books/V1-assembly-integration-test/analysis/ch09_mechanical.py

Writes analysis/ch09_mechanical.json and analysis/NUMBERS_ch09.md.
Dependencies: numpy, scipy (and the PSD helpers copied from 00_baseline_check.py).

Sections
  R  random vibration: envelope, tolerances, run-up levels, input displacement,
     SDOF responses by Miles' equation checked by numerical integration,
     equivalent quasi-static loads, shaker force
  S  sine vibration: sweep time, displacement demand, crossover, response at the
     first mode and the notch it needs
  G  signature sweeps: sweep times, time in the half-power band, synthetic
     pre/post transfer functions and the SpaceX acceptance criteria
  K  shock: random-equivalent shock response spectrum (LSP-REQ-317.01 note 3)

Sources: GSFC-STD-7000B [GEVS] Tables 2.2-2, 2.4-4, section 1.13 and App. B;
SpaceX RPUG v11 [SPX-RPUG] Tables 4-2, 4-6, 6-3; LSP-REQ-317.01 Rev B [LSP-317]
Table 1; S1 EOSAT1_EXTENSIONS E-07, E-12, E-13 for first-mode goals and Q.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad

HERE = Path(__file__).resolve().parent
G0 = 9.80665
R: dict[str, dict] = {}


def rec(key, value, unit, inputs, check, label="calculated", fmt=None):
    R[key] = dict(value=value, unit=unit, inputs=inputs, check=check, label=label, fmt=fmt)
    v = value if isinstance(value, str) else (fmt.format(value) if fmt else f"{value:.4g}")
    print(f"{key:<40} {v:>14} {unit:<8} | {check}")


# --- PSD helpers (same conventions as 00_baseline_check.py) ----------------
def grms_cf(bp):
    tot = 0.0
    for (f1, p1), (f2, p2) in zip(bp[:-1], bp[1:]):
        n = math.log(p2 / p1) / math.log(f2 / f1)
        tot += p1 * f1 * math.log(f2 / f1) if abs(n + 1) < 1e-12 else p1 * f1 / (n + 1) * ((f2 / f1) ** (n + 1) - 1)
    return math.sqrt(tot)


def asd_at(bp, f):
    fs = np.array([b[0] for b in bp]); ps = np.array([b[1] for b in bp])
    return np.exp(np.interp(np.log(f), np.log(fs), np.log(ps)))


def slope(f_lo, f_a, p, f_b, f_hi, up, dn):
    nu, nd = up / (10 * math.log10(2)), dn / (10 * math.log10(2))
    return [(f_lo, p * (f_lo / f_a) ** nu), (f_a, p), (f_b, p), (f_hi, p * (f_hi / f_b) ** nd)]


WM = slope(20, 80, 0.04, 500, 2000, 3.0, -3.0)                      # GEVS Table 2.4-4
MPE = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]  # RPUG Table 4-6


def env(f):
    return np.maximum(2.0 * asd_at(MPE, f), asd_at(WM, f))


FG = np.geomspace(20, 2000, 20001)


def grms_num(fn_asd, f1=20, f2=2000, n=200001):
    f = np.geomspace(f1, f2, n)
    return math.sqrt(np.trapezoid(fn_asd(f), f))


def miles(fn, q):
    return math.sqrt(math.pi / 2 * fn * q * float(env(np.array([fn]))[0]))


def sdof_numeric(fn, q):
    """Exact base-excitation SDOF absolute-acceleration response to the envelope."""
    zeta = 1 / (2 * q)
    f = np.geomspace(20, 2000, 400001)
    r = f / fn
    h2 = (1 + (2 * zeta * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * zeta * r) ** 2)
    return math.sqrt(np.trapezoid(h2 * env(f), f))


def random_part():
    print("\n== R Random vibration ==")
    g_env = grms_num(env)
    bp_env = list(zip(FG, env(FG)))
    rec("R.env_grms", g_env, "grms", "max(2 x RPUG MPE, GEVS 2.4-4)", f"closed form on dense break points {grms_cf(bp_env):.3f}; NUMBERS H1.5 8.19", fmt="{:.2f}")
    wm_gov = asd_at(WM, FG) > 2 * asd_at(MPE, FG)
    edges = FG[np.flatnonzero(np.diff(wm_gov.astype(int)))]
    rec("R.wm_band_lo_hz", float(edges[0]), "Hz", "crossing", "H1.6 59.9 Hz", fmt="{:.1f}")
    rec("R.wm_band_hi_hz", float(edges[1]), "Hz", "crossing", "H1.6 667 Hz", fmt="{:.0f}")
    # share of the mean square carried in the workmanship band
    f = np.geomspace(20, 2000, 200001)
    e = env(f)
    m = (f >= edges[0]) & (f <= edges[1])
    share = np.trapezoid(e * m, f) / np.trapezoid(e, f)
    rec("R.wm_band_share_pct", 100 * share, "%", "integral of envelope inside 59.9-667 Hz / total", "between 0 and 100", fmt="{:.0f}")
    # envelope ASD at selected frequencies used in the text
    for fx in (100, 200, 300, 2000):
        rec(f"R.env_asd_{fx}hz", float(env(np.array([fx]))[0]), "g2/Hz", "envelope", "read off profile", fmt="{:.4f}")
    # tolerances GEVS 1.13: ASD +/-3 dB, rms +/-10 %
    rec("R.tol_grms_lo", 0.9 * g_env, "grms", "-10 % (GEVS 1.13)", "rms band", fmt="{:.2f}")
    rec("R.tol_grms_hi", 1.1 * g_env, "grms", "+10 % (GEVS 1.13)", "rms band", fmt="{:.2f}")
    rec("R.tol_3db_factor", 10 ** 0.3, "-", "+3 dB on ASD", "x1.995, i.e. x sqrt(2) on grms", fmt="{:.3f}")
    # abort at +/-6 dB [ASSUMPTION: test-house practice, set in procedure]
    rec("R.abort_6db_grms_if_whole_band", g_env * 10 ** (6 / 20), "grms", "[ASSUMPTION] abort line +6 dB applied over the whole band", "x2.0 in grms", fmt="{:.1f}")
    # run-up levels
    for db in (-12, -6, -3, 0):
        rec(f"R.runup_{abs(db)}db_grms", g_env * 10 ** (db / 20), "grms", f"{db} dB level", "grms scales by 10^(dB/20)", fmt="{:.2f}")
    # input displacement (shaker table) from the envelope
    msd = quad(lambda x: float(env(np.array([x]))[0]) / (2 * math.pi * x) ** 4, 20, 2000, limit=400, points=[50, 59.9, 80, 500, 667, 700, 800, 925])[0]
    d_rms = math.sqrt(msd) * G0
    rec("R.input_disp_rms_mm", d_rms * 1e3, "mm rms", "sqrt(int ASD/(2 pi f)^4) x g0", "dominated by 20 Hz end", fmt="{:.3f}")
    rec("R.input_disp_3sig_pp_mm", 6 * d_rms * 1e3, "mm p-p", "2 x 3 sigma", "far below a 25.4 mm stroke", fmt="{:.2f}")
    # 20 Hz lower-bound check: if all ASD at 20 Hz sat at 20 Hz
    a20 = float(env(np.array([20.0]))[0])
    rec("R.input_disp_check_20hz_mm", math.sqrt(a20 * 20) * G0 / (2 * math.pi * 20) ** 2 * 1e3, "mm rms", "ASD(20) x 20 Hz band lumped at 20 Hz", "same order as integral", fmt="{:.3f}")
    # SDOF responses
    for fn, q in ((100, 10), (100, 25), (200, 10), (300, 10), (300, 25)):
        gm = miles(fn, q); gn = sdof_numeric(fn, q)
        rec(f"R.miles_{fn}hz_q{q}_grms", gm, "grms", f"Miles, fn={fn} Hz, Q={q}", f"numerical SDOF {gn:.2f} grms ({100*(gn-gm)/gm:+.1f} %)", fmt="{:.1f}")
        R[f"R.miles_{fn}hz_q{q}_grms"]["numeric"] = gn
        rec(f"R.miles_{fn}hz_q{q}_3sig_g", 3 * gm, "g", "3 x Miles", "Gaussian 99.73 %", fmt="{:.0f}")
    # relative displacement of the 100 Hz mode (rattle space)
    gm = miles(100, 10)
    rec("R.rel_disp_100hz_3sig_mm", 3 * gm * G0 / (2 * math.pi * 100) ** 2 * 1e3, "mm 0-pk", "3 x grms g0/(2 pi f)^2", "pseudo-static", fmt="{:.2f}")
    # compare with quasi-static design load 17 g lateral (series baseline), test 1.25x
    rec("R.qs_lateral_test_g", 1.25 * 17.0, "g", "1.25 x 17 g (EOSAT1_SERIES_BASELINE)", "protoflight factor GEVS Table 2.2-2", fmt="{:.2f}")
    # Note: a mode with modal mass fraction < 1 makes CG acceleration lower than the 3-sigma tip value.
    # shaker force for random: 25 kg moving mass [V1-X14 ASSUMPTION]
    rec("R.shaker_force_random_kN", 25 * 3 * g_env * G0 / 1e3, "kN", "25 kg x 3 sigma input", "H1.8 and V1-X14 6 kN", fmt="{:.2f}")
    # duration and number of cycles at the first mode in 60 s
    rec("R.cycles_100hz_60s", 100 * 60, "cycles", "fn x 60 s", "fatigue exposure per axis", fmt="{:.0f}")
    return g_env


def sine_part():
    print("\n== S Sine vibration ==")
    a_pf = 1.25 * 1.5
    rec("S.pf_level_lat_g", a_pf, "g", "1.25 x 1.5 g lateral (RPUG Table 4-2)", "GEVS Table 2.2-2 factor", fmt="{:.3f}")
    rec("S.pf_level_ax_g", 1.25 * 1.4, "g", "1.25 x 1.4 g axial", "", fmt="{:.2f}")
    octs = math.log2(100 / 5)
    rec("S.sweep_min", octs / 4, "min", "5-100 Hz at 4 oct/min", f"{octs:.3f} oct; H2.1", fmt="{:.2f}")
    d5 = a_pf * G0 / (2 * math.pi * 5) ** 2
    v5 = a_pf * G0 / (2 * math.pi * 5)
    rec("S.disp_5hz_mm", d5 * 1e3, "mm 0-pk", "a/(2 pi f)^2", f"v/omega route {v5/(2*math.pi*5)*1e3:.2f} mm", fmt="{:.1f}")
    rec("S.vel_5hz_m_s", v5, "m/s 0-pk", "a/omega", "typical shaker limit ~1-2 m/s", fmt="{:.3f}")
    fc = math.sqrt(a_pf * G0 / 12.7e-3) / (2 * math.pi)
    rec("S.crossover_hz", fc, "Hz", "12.7 mm 0-pk [ASSUMPTION stroke]", f"d(fc) = {a_pf*G0/(2*math.pi*fc)**2*1e3:.2f} mm", fmt="{:.2f}")
    rec("S.gevs_limit_f1_hz", 150.0, "Hz", "1.5 x 100 Hz (GEVS App. B 2.4.3)", "H2.4", fmt="{:.0f}")
    rec("S.s1_goal_f1_hz", 100.0, "Hz", "S1 E-07 design goal", "below 150 Hz => sine test planned", label="read (S1)", fmt="{:.0f}")
    # response at f1 = 100 Hz (top of band) for Q 10 and 25
    lim = 1.25 * 17.0
    for q in (10, 25):
        resp = q * a_pf  # transmissibility at resonance ~ Q (exact sqrt(1+(1/Q)^2)*Q)
        exact = a_pf * math.sqrt(1 + (2 * (1 / (2 * q))) ** 2) / (2 * (1 / (2 * q)))
        rec(f"S.resp_100hz_q{q}_g", resp, "g", f"Q x {a_pf} g", f"exact transmissibility {exact:.2f} g", fmt="{:.1f}")
        notch = 20 * math.log10(lim / exact) if exact > lim else 0.0
        rec(f"S.notch_q{q}_db", notch, "dB", f"limit {lim:.2f} g", "0 if no notch needed", fmt="{:.1f}")
    # sweep of 6 oct/min alternative (GEVS note 3)
    rec("S.sweep_6oct_min", octs / 6, "min", "5-100 Hz at 6 oct/min", "faster sweep lowers overstress", fmt="{:.2f}")
    # number of cycles in half-power band at 4 oct/min for fn = 100 Hz, Q = 10
    band_oct = math.log2(1 + 1 / 10)
    t_band = band_oct / 4 * 60
    rec("S.t_halfpower_4oct_s", t_band, "s", "log2(1+1/Q)/rate", f"{t_band*100:.0f} cycles at 100 Hz", fmt="{:.2f}")


def signature_part():
    print("\n== G Signature sweeps ==")
    octs = math.log2(2000 / 5)
    rec("G.sweep_5_2000_2oct_min", octs / 2, "min", "5-2000 Hz at 2 oct/min, 0.1 g [V1-X04 <=3 oct/min]", f"{octs:.2f} oct", fmt="{:.2f}")
    rec("G.sweep_5_2000_3oct_min", octs / 3, "min", "at 3 oct/min", "", fmt="{:.2f}")
    band_oct = math.log2(1 + 1 / 10)
    rec("G.t_halfpower_2oct_s", band_oct / 2 * 60, "s", "time in half-power band, Q=10, 2 oct/min", f"{band_oct/2*60*100:.0f} cycles at 100 Hz", fmt="{:.2f}")
    # resolution needed: 10 % criterion at 100 Hz -> 10 Hz; random signature with 1 Hz lines
    rec("G.criterion_freq_100hz_hz", 10.0, "Hz", "10 % of 100 Hz (RPUG Table 6-3)", "", fmt="{:.0f}")
    # synthetic pre/post FRF: 8 % frequency drop and Q 10 -> 8
    f = np.geomspace(20, 2000, 20001)

    def T(fn, q):
        z = 1 / (2 * q); r = f / fn
        return np.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))
    pre = T(100, 10); post = T(92, 8)
    fpre, fpost = f[pre.argmax()], f[post.argmax()]
    df = (fpost - fpre) / fpre * 100
    da = (post.max() - pre.max()) / pre.max() * 100
    rec("G.synth_pre_peak_hz", float(fpre), "Hz", "synthetic SDOF 100 Hz, Q 10", "", fmt="{:.1f}")
    rec("G.synth_post_peak_hz", float(fpost), "Hz", "synthetic SDOF 92 Hz, Q 8", "", fmt="{:.1f}")
    rec("G.synth_freq_shift_pct", float(df), "%", "peak frequency change", "pass if |.| < 10 %", fmt="{:+.1f}")
    rec("G.synth_amp_shift_pct", float(da), "%", "peak amplitude change", "pass if |.| < 30 %", fmt="{:+.1f}")
    rec("G.stiffness_loss_8pct_pct", (1 - 0.92 ** 2) * 100, "%", "f ~ sqrt(k): 1 - 0.92^2", "a mass gain gives the same shift", fmt="{:.1f}")
    rec("G.stiffness_loss_12pct_pct", (1 - 0.88 ** 2) * 100, "%", "f1 down 12 %", "fails 10 % criterion", fmt="{:.1f}")
    rec("G.mass_gain_for_8pct_pct", (1 / 0.92 ** 2 - 1) * 100, "%", "f ~ 1/sqrt(m)", "same shift as the 15.4 % stiffness loss", fmt="{:.1f}")


def shock_part():
    print("\n== K Shock: random-equivalent SRS (LSP-317 note 3, Q = 10, 3 sigma) ==")
    for fn in (100, 500, 1000, 2000):
        rec(f"K.srs_eq_{fn}hz_g", 3 * miles(fn, 10), "g", "3 x Miles(fn, Q=10) of the protoflight envelope", "LSP note 3 compares with the qual shock SRS", fmt="{:.0f}")
    rec("K.lsp_above2k_limit_2000hz_g", 0.8 * 2000, "g", "0.8 x f (LSP note 3, 50 in/s)", "applies above 2000 Hz", fmt="{:.0f}")


def problems_part():
    print("\n== P Values quoted in the text and problem answers ==")
    rec("P.stiffness_loss_10pct_pct", (1 - 0.90 ** 2) * 100, "%", "f down 10 %", "limit of the SPX criterion", fmt="{:.0f}")
    rec("P.mass_gain_12pct_pct", (1 / 0.88 ** 2 - 1) * 100, "%", "f down 12 %", "Problem 3", fmt="{:.1f}")
    a_pf = 1.875
    rec("P.input_5hz_disp_limited_g", 12.7e-3 * (2 * math.pi * 5) ** 2 / G0, "g", "12.7 mm at 5 Hz", "below crossover", fmt="{:.2f}")
    rec("P.gauss_exceed_3sig_pct", 100 * math.erfc(3 / math.sqrt(2)), "%", "two-sided P(|x| > 3 sigma)", "", fmt="{:.2f}")
    rec("P.halfpower_oct_q10", math.log2(1 + 1 / 10), "oct", "log2(1 + 1/Q)", "", fmt="{:.3f}")
    # Problem 2: 135 Hz mode, input at 100 Hz, Q 10
    z = 0.05; r = 100 / 135
    T = math.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))
    rec("P.p2_T_at_100hz", T, "-", "135 Hz mode, Q 10, r = 0.741", "", fmt="{:.2f}")
    rec("P.p2_resp_g", T * a_pf, "g", "x 1.875 g", "", fmt="{:.1f}")
    # Problem 4: apparent mass at resonance ~ Q x modal mass (upper bound, 100 % modal mass)
    rec("P.p4_apparent_mass_kg", 10 * 12.4, "kg", "Q x 12.4 kg", "upper bound", fmt="{:.0f}")
    # Problem 5: qualification MPE + 6 dB at 1000 Hz (MPE 0.03 g2/Hz)
    rec("P.p5_srs_qual_1000hz_g", 3 * math.sqrt(math.pi / 2 * 1000 * 10 * 4 * 0.03), "g", "3 Miles with 4 x 0.03 g2/Hz", "", fmt="{:.0f}")
    # Problem 7: run-up damage share, b = 4 on grms
    w = [(30, -12), (20, -6), (15, -3)]
    d_run = sum(t * 10 ** (4 * db / 20) for t, db in w)
    rec("P.p7_runup_share_pct", 100 * d_run / (d_run + 60), "%", "damage ~ G^4 t", "", fmt="{:.1f}")


def main():
    random_part(); sine_part(); signature_part(); shock_part(); problems_part()
    with open(HERE / "ch09_mechanical.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    lines = ["# V1 Chapter 9 — number log", "",
             "Generated by `analysis/ch09_mechanical.py` (rerun to refresh). Inputs: NUMBERS.md H1/H2 profiles "
             "(GEVS Table 2.4-4, SPX-RPUG Table 4-6 and 4-2), GEVS Table 2.2-2 factors and §1.13 tolerances, "
             "S1 E-07/E-12/E-13 (first-mode goal 100 Hz, Q = 10, imager bracket 300 Hz). "
             "Assumptions: 12.7 mm 0-pk shaker stroke and 25 kg moving mass (V1-X14); abort at ±6 dB "
             "(test-house practice); synthetic post-test SDOF (92 Hz, Q 8).", "",
             "| ID | Value | Unit | Inputs | Independent check | Label |", "|---|---|---|---|---|---|"]
    for k, v in R.items():
        val = v["value"] if isinstance(v["value"], str) else (v["fmt"].format(v["value"]) if v["fmt"] else f"{v['value']:.4g}")
        lines.append(f"| {k} | {val} | {v['unit']} | {v['inputs']} | {v['check']} | {v['label']} |")
    (HERE / "NUMBERS_ch09.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{len(R)} numbers -> NUMBERS_ch09.md")


if __name__ == "__main__":
    main()
