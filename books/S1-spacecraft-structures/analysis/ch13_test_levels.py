#!/usr/bin/env python3
"""S1 Ch. 13 -- EOSAT-1 mechanical test levels, tolerances, durations, sine burst and pre-test prediction.

Sources of inputs:
  SPX-RPUG v11 Table 4-6 random MPE breakpoints; Table 4-1 QS limit loads 10 g / 17 g (E-02);
    Table 4-2 sine MPE 1.4 g axial / 1.5 g lateral 5-100 Hz (E-04).
  GEVS GSFC-STD-7000B Table 2.4-4 workmanship spectrum.
  ECSS-E-ST-10-03C Rev.1 Table 4-1 tolerances (random PSD -1/+3 dB 20-1000 Hz, +-3 dB 1000-2000 Hz,
    overall g rms +-10 %; sine amplitude +-10 %; static -0/+10 %); Table 6-6 protoflight
    (random MPE + 3 dB, 1 min/axis; sine KQ x limit, 4 oct/min, 5-100 Hz; sine burst KQ x limit);
    6.5.2.7 resonance search before/after: frequency shift < 5 %, amplitude shift < 20 %.
  ECSS-E-ST-32-10 KQ = 1.25.  E-04 survey 0.25 g, 5-2000 Hz, 2 oct/min.
  Values from other S1 chapters are in FROM_CHAPTERS and cited in NUMBERS_ch13.md.
Writes analysis/out/ch13_test_levels.json.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
G0 = 9.80665

# Values taken from other chapters of this volume (see NUMBERS_ch13.md for the row each comes from)
_c8 = json.loads((OUT / "ch08_dynamics.json").read_text())
FROM_CHAPTERS = {
    "modes_x": [(m["f"], m["meff"]) for m in _c8["WE8.1"]["models"]["x"]["modes"]],   # Ch. 8 WE 8.1
    "modes_y": [(m["f"], m["meff"]) for m in _c8["WE8.1"]["models"]["y"]["modes"]],
    "f1_axial_Hz": 300.0,        # sine-burst amplification only: lowest axial unit mode taken as the imager mount (E-13)
    "imager_fn_Hz": 300.0, "Q": 10.0,
}


def grms_bp(f, p):
    tot = 0.0
    for (f1, p1), (f2, p2) in zip(zip(f, p), zip(f[1:], p[1:])):
        n = math.log(p2 / p1) / math.log(f2 / f1)
        tot += p1 * f1 * math.log(f2 / f1) if abs(n + 1) < 1e-12 else p1 * f1 / (n + 1) * ((f2 / f1) ** (n + 1) - 1)
    return math.sqrt(tot)


def asd_at(fq, f, p):
    return np.exp(np.interp(np.log(fq), np.log(f), np.log(p)))


def main():
    spx_f = [20, 50, 700, 800, 925, 2000]
    spx_p = [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644]
    wm_f = [20, 80, 500, 2000]
    nwm = 3.0 / (10 * math.log10(2))   # +/-3 dB/oct exactly, anchored on the 0.04 plateau as tools/testlevels (review 2026-12-03)
    wm_p = [0.04 * (20 / 80) ** nwm, 0.04, 0.04, 0.04 * (500 / 2000) ** nwm]
    fq = np.geomspace(20, 2000, 40001)
    mpe = asd_at(fq, spx_f, spx_p); wm = asd_at(fq, wm_f, wm_p)
    env = np.maximum(2 * mpe, wm)
    g = {"mpe": grms_bp(spx_f, spx_p), "mpe3": grms_bp(spx_f, [2 * x for x in spx_p]), "wm": grms_bp(wm_f, wm_p),
         "env_numeric": math.sqrt(np.trapezoid(env, fq))}
    # crossings of 2*MPE and workmanship (closed form on the straight segments)
    f_x1 = 80 * (0.03 / 0.04) ** (1 / nwm)    # wm = 0.04 (f/80)^n reaches 0.03 inside the 2*MPE plateau 50-700 Hz
    f_x2 = 500 * (0.04 / 0.03) ** (1 / nwm)   # wm = 0.04 (500/f)^n falls to 0.03 inside the same plateau
    env_f = [20, 50, f_x1, 80, 500, f_x2, 700, 800, 925, 2000]
    env_p = [0.02, 0.03, 0.03, 0.04, 0.04, 0.03, 0.03, 0.06, 0.06, 2 * 0.00644]
    g["env_breakpoints"] = grms_bp(env_f, env_p)
    # tolerance bands (ECSS-E-ST-10-03 Table 4-1)
    lo_db = np.where(fq <= 1000, -1.0, -3.0); hi_db = 3.0
    g["tol_lo"] = math.sqrt(np.trapezoid(env * 10 ** (lo_db / 10), fq))
    g["tol_hi"] = math.sqrt(np.trapezoid(env * 10 ** (hi_db / 10), fq))
    g["overall_lo"], g["overall_hi"] = 0.9 * g["env_numeric"], 1.1 * g["env_numeric"]
    # input displacement and velocity rms of the test spectrum
    w = 2 * math.pi * fq
    a2 = env * G0**2
    g["v_rms_mm_s"] = 1e3 * math.sqrt(np.trapezoid(a2 / w**2, fq))
    g["d_rms_mm"] = 1e3 * math.sqrt(np.trapezoid(a2 / w**4, fq))
    g["d_3sig_pp_mm"] = 2 * 3 * g["d_rms_mm"]
    # levels table
    levels = {
        "RPUG protoflight (MPE, 1 min/axis)": g["mpe"],
        "ECSS protoflight element (MPE + 3 dB, 1 min/axis)": g["mpe3"],
        "ECSS qualification element (MPE + 3 dB, 2 min/axis)": g["mpe3"],
        "ECSS acceptance element (MPE, 1 min/axis)": g["mpe"],
        "GEVS protoflight (limit + 3 dB, floor workmanship, 1 min/axis)": g["env_numeric"],
        "EOSAT-1 adopted (E-03)": g["env_numeric"],
    }
    # durations
    oct_survey = math.log2(2000 / 5)
    t_survey_min = oct_survey / 2.0
    oct_sine = math.log2(100 / 5)
    t_sine_min = oct_sine / 4.0
    # random ramp: -12, -6, -3 dB for 30 s each then full level 60 s (ASSUMPTION, common practice)
    t_rand_min = (3 * 30 + 60) / 60
    # sequence per axis: survey, random (with ramp), survey; plus one fixture-only survey at start
    t_axis = 2 * t_survey_min + t_rand_min
    t_total_shaker = 3 * t_axis + t_survey_min
    # number of cycles of the imager mode during 1 min (Rice: about f_n per second for narrow band)
    n_cyc_imager = 60 * FROM_CHAPTERS["imager_fn_Hz"]
    # survey displacement at 5 Hz, 0.25 g
    d_survey_5 = 0.25 * G0 / (2 * math.pi * 5) ** 2
    # sine (teaching, E-04) KQ x MPE
    KQ = 1.25
    sine_ax, sine_lat = KQ * 1.4, KQ * 1.5
    d_sine_5_ax = sine_ax * G0 / (2 * math.pi * 5) ** 2
    # sine burst: KQ x limit 10 g axial = 12.5 g; frequency 25 Hz (ASSUMPTION, well below f1)
    a_sb = KQ * 10.0
    f_sb = 25.0
    r = f_sb / FROM_CHAPTERS["f1_axial_Hz"]
    zeta = 1 / (2 * FROM_CHAPTERS["Q"])
    amp = 1 / math.sqrt((1 - r**2) ** 2 + (2 * zeta * r) ** 2)
    d_sb = a_sb * G0 / (2 * math.pi * f_sb) ** 2
    v_sb = a_sb * G0 / (2 * math.pi * f_sb)
    m_fixture = 8.0                       # ASSUMPTION: test pod plus adapter plate
    F_sb = (12.40 + m_fixture) * a_sb * G0
    # sine burst lateral: KQ x 17 g
    a_sb_lat = KQ * 17.0
    F_sb_lat = (12.40 + m_fixture) * a_sb_lat * G0
    f1x = FROM_CHAPTERS["modes_x"][0][0]
    rl = f_sb / f1x
    amp_lat = 1 / math.sqrt((1 - rl**2) ** 2 + (2 * zeta * rl) ** 2)
    # pre-test prediction: interface (shaker) force from the lateral modes of Ch. 8 vs the QS test force
    out_modes = {}
    for ax_, key, n_lim in (("x", "modes_x", 17.0), ("y", "modes_y", 17.0)):
        for Q in (10.0, 25.0):
            rows = []; m_modal = 0.0
            for f_r, me in FROM_CHAPTERS[key]:
                if f_r > 2000:
                    continue
                a_r = math.sqrt(math.pi / 2 * f_r * Q * float(asd_at(np.array([f_r]), env_f, env_p)[0]))
                rows.append({"f": f_r, "meff": me, "grms": a_r, "F3_N": 3 * a_r * G0 * me})
                m_modal += me
            m_res = 12.40 - m_modal                                    # residual + support mass moves with the base
            F_res = 3 * g["env_numeric"] * G0 * m_res
            F3 = math.sqrt(sum(r_["F3_N"] ** 2 for r_ in rows) + F_res ** 2)
            F_des = KQ * n_lim * G0 * 12.40
            out_modes[f"{ax_}_Q{int(Q)}"] = {"rows": rows, "m_residual": m_res, "F_residual_N": F_res,
                                             "F_3sig_SRSS_N": F3, "F_QS_test_N": F_des, "ratio": F3 / F_des}
    # notch for the Y axis at Q = 10: depth on +-10 % bands around the two largest force contributors
    yq = out_modes["y_Q10"]
    big = sorted(yq["rows"], key=lambda r_: -r_["F3_N"])[:2]
    def srss_with(depth_db):
        fac = 10 ** (depth_db / 20)          # force scales with sqrt(ASD): ASD factor 10^(dB/10) -> force 10^(dB/20)
        tot = yq["F_residual_N"] ** 2
        for r_ in yq["rows"]:
            k = fac if any(abs(r_["f"] - b["f"]) < 1e-9 for b in big) else 1.0
            tot += (k * r_["F3_N"]) ** 2
        return math.sqrt(tot)
    lo, hi = -20.0, 0.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if srss_with(mid) < yq["F_QS_test_N"] else (lo, mid)
    notch = {"bands_Hz": [[0.9 * b["f"], 1.1 * b["f"]] for b in big], "depth_dB": lo,
             "F_after_N": srss_with(lo), "F_before_N": yq["F_3sig_SRSS_N"]}
    fqn = np.geomspace(20, 2000, 40001)
    envn = asd_at(fqn, env_f, env_p)
    for b0, b1 in notch["bands_Hz"]:
        envn = np.where((fqn >= b0) & (fqn <= b1), envn * 10 ** (lo / 10), envn)
    notch["grms_notched"] = math.sqrt(np.trapezoid(envn, fqn))
    # imager pre-test prediction (H5 reproduced)
    fn = FROM_CHAPTERS["imager_fn_Hz"]
    asdn = float(asd_at(np.array([fn]), env_f, env_p)[0])
    imager = math.sqrt(math.pi / 2 * fn * FROM_CHAPTERS["Q"] * asdn)
    # signature criteria
    crit = {"freq_shift_pct": 5.0, "amp_shift_pct": 20.0, "meff_threshold_pct": 10.0}
    shift_example = {"before_Hz": 300.0, "after_Hz": 279.0}
    shift_example["shift_pct"] = 100 * (shift_example["after_Hz"] - shift_example["before_Hz"]) / shift_example["before_Hz"]
    # stiffness loss implied by a frequency shift (f ~ sqrt(k))
    shift_example["k_loss_pct"] = 100 * (1 - (shift_example["after_Hz"] / shift_example["before_Hz"]) ** 2)
    k5 = 100 * (1 - 0.95**2)
    return {"grms": g, "env_breakpoints": list(zip(env_f, env_p)), "levels": levels,
            "t_survey_min": t_survey_min, "t_sine_min": t_sine_min, "t_rand_min": t_rand_min,
            "t_axis_min": t_axis, "t_total_shaker_min": t_total_shaker, "n_cycles_imager_1min": n_cyc_imager,
            "d_survey_5Hz_mm_peak": d_survey_5 * 1e3, "sine_ax_g": sine_ax, "sine_lat_g": sine_lat,
            "d_sine_5Hz_ax_mm_peak": d_sine_5_ax * 1e3,
            "sine_burst": {"a_g": a_sb, "f_Hz": f_sb, "amp_factor": amp, "a_at_cg_g": a_sb * amp,
                           "d_mm_peak": d_sb * 1e3, "d_mm_pp": 2 * d_sb * 1e3, "v_m_s": v_sb,
                           "m_fixture_kg": m_fixture, "F_N": F_sb, "a_lat_g": a_sb_lat, "F_lat_N": F_sb_lat,
                           "f1_lat_Hz": f1x, "amp_lat": amp_lat, "a_lat_at_cg_g": a_sb_lat * amp_lat,
                           "f_max_for_5pct_lat_Hz": f1x * math.sqrt(1 - 1 / 1.05)},
            "primary_mode": out_modes, "notch_y": notch, "imager_grms": imager, "imager_3sig": 3 * imager,
            "signature_criteria": crit, "shift_example": shift_example, "k_loss_at_5pct": k5,
            "from_chapters": FROM_CHAPTERS}


if __name__ == "__main__":
    r = main()
    OUT.mkdir(exist_ok=True)
    (OUT / "ch13_test_levels.json").write_text(json.dumps(r, indent=2))
    print(json.dumps(r, indent=1))
