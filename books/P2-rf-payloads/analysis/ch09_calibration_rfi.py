#!/usr/bin/env python3
"""P2 Chapter 9 -- two-point calibration error budget (WE9.3) and the ITU-R
RS.2017 interference thresholds (Section 9.6).

Run: python3 analysis/ch09_calibration_rfi.py -> stdout + ch09_calibration_rfi.json
All error magnitudes are ASSUMPTIONS stated in the chapter; the RS.2017 table
values are from ITU-RS2017 Table 2 and are reproduced from P = k dTe B.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
H, KB = 6.62607015e-34, 1.380649e-23
F = 183.31e9

def tb_rj(T, f):
    return (H * f / KB) / math.expm1(H * f / (KB * T))

R = {}
# ---------------------------------------------------------------- calibration points
Tc = tb_rj(2.725, F)          # cold sky, RJ-equivalent brightness at 183 GHz
T_nd = 300.0                  # [ASSUMPTION] noise-diode excess brightness at the antenna reference plane
Th = Tc + T_nd                # hot point = cold sky + diode
R.update(Tc_K=Tc, T_nd_K=T_nd, Th_K=Th)

# error terms (1-sigma, K) [ASSUMPTIONS]
dTc = 0.25                    # cold-view residual (spillover onto spacecraft/Earth after correction)
dTh = 0.002 * T_nd            # diode excess noise drift between intercalibrations, 0.2 %
nonlin_max = 0.30             # residual quadratic nonlinearity, peak at mid-scale
d_beam = 0.30                 # antenna-pattern (beam efficiency) correction residual
nedt_cal = 0.197 / math.sqrt(32)   # calibration-count noise, 32 samples averaged (ch09_radiometer tau)

def interp_weights(Ts):
    wc = (Th - Ts) / (Th - Tc)
    wh = (Ts - Tc) / (Th - Tc)
    return wc, wh

def budget(Ts):
    wc, wh = interp_weights(Ts)
    x = (Ts - Tc) / (Th - Tc)
    e_c = abs(wc) * dTc
    e_h = abs(wh) * dTh
    e_nl = nonlin_max * 4 * x * (1 - x)          # zero at both calibration points, peak 0.30 at x = 0.5
    e_cal = math.hypot(wc, wh) * nedt_cal
    terms = dict(cold=e_c, hot=e_h, nonlinearity=e_nl, beam=d_beam, cal_noise=e_cal)
    total = math.sqrt(sum(v * v for v in terms.values()))
    return terms, total

Ts = 250.0
terms, total = budget(Ts)
R["scene_K"] = Ts
R.update({f"err_{k}_K": v for k, v in terms.items()})
R["err_total_rss_K"] = total
# limiting-case checks: at Ts = Tc only the cold term (and beam, cal noise) remain; at Ts = Th only hot
tc_terms, _ = budget(Tc)
th_terms, _ = budget(Th)
R["check_at_Tc_cold_term_K"] = tc_terms["cold"]
R["check_at_Tc_hot_term_K"] = tc_terms["hot"]
R["check_at_Th_hot_term_K"] = th_terms["hot"]
R["check_at_Th_cold_term_K"] = th_terms["cold"]
# error if CMB taken as 2.725 K instead of its RJ brightness (classic mistake), at 250 K scene
wc, _ = interp_weights(Ts)
R["error_if_cmb_2p725_K"] = wc * (2.725 - Tc)
# extrapolation example: a scene above the hot point (e.g. 320 K) -> cold weight negative
R["wc_at_320K"] = interp_weights(320.0)[0]

ts_grid = np.linspace(0, 330, 67)
grid_total = [budget(t)[1] for t in ts_grid]

# ---------------------------------------------------------------- RS.2017 Table 2 reproduction
# band, reference bandwidth (Hz), required dTe (K), published max interference (dBW), exceedance %
rs2017 = [
    ("1.370-1.427 GHz", 27e6, 0.05, -174, "0.1"),
    ("23.6-24 GHz", 200e6, 0.05, -166, "0.01"),
    ("31.3-31.8 GHz", 200e6, 0.05, -166, "0.01"),
    ("50.2-50.4 GHz", 200e6, 0.05, -166, "0.01"),
    ("52.6-59.3 GHz", 100e6, 0.05, -169, "0.01"),
    ("86-92 GHz", 100e6, 0.05, -169, "0.01"),
    ("164-167 GHz (nadir)", 200e6, 0.1, -163, "0.01"),
    ("174.8-191.8 GHz (nadir)", 200e6, 0.1, -163, "0.01"),
    ("174.8-191.8 GHz (limb)", 10e6, 0.005, -189, "1"),
]
rows = []
for band, bw, dte, pub, pct in rs2017:
    p = KB * dte * bw
    thr = 10 * math.log10(0.2 * p)
    rows.append(dict(band=band, bw_MHz=bw / 1e6, dTe_K=dte, P_dBW=10 * math.log10(p),
                     thr_dBW=thr, published_dBW=pub, diff_dB=thr - pub, exceed_pct=pct))
R["rs2017_max_abs_diff_dB"] = max(abs(r["diff_dB"]) for r in rows)
# what brightness error the 183 GHz threshold represents in a 2 GHz channel if the
# interferer is spread uniformly over the 200 MHz reference bandwidth only
I_w = 10 ** (-163 / 10)
R["dT_from_-163dBW_in_200MHz_K"] = I_w / (KB * 200e6)
R["dT_from_-163dBW_spread_over_2GHz_channel_K"] = I_w / (KB * 2e9)

out = dict(results=R, rs2017=rows, fig93=dict(ts=ts_grid.tolist(), total=grid_total,
                                              Tc=Tc, Th=Th))
(HERE / "ch09_calibration_rfi.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in R.items():
    print(f"{k:42s} {v:.6g}")
for r in rows:
    print(f"{r['band']:26s} P={r['P_dBW']:.2f} thr={r['thr_dBW']:.2f} pub={r['published_dBW']} diff={r['diff_dB']:+.2f}")
