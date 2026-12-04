#!/usr/bin/env python3
"""P2 Chapter 14 -- WE14.2 Y-factor noise-figure measurement of the EOSAT-1/AIS front end,
its sensitivities, the TVAC test temperatures for the payload (via tools/testlevels), and
problem answers.

Inputs
  ch02/ch04  front-end noise temperature referred to the antenna terminal: T_sys - T_ant,
             baseline E3 (T_sys 371.3 K) and with the recommended pre-LNA low-pass of P2-DR-04
             (T_sys 397.9 K); T_ant 290 K (E3)
  [ASSUMPTION] noise source ENR 15 dB (WE14.2), calibration uncertainty +-0.2 dB; cold-state
             physical temperature 296 K against the 290 K that the ENR definition uses;
             measurement bandwidth 25 kHz, integration 1 s per state
  IR-THM-01 (Ch. 1 Table 1.5) operating -20..+50 C, non-operating -30..+60 C
  tools/testlevels: GEVS (GSFC-STD-7000B) and ECSS-E-ST-10-03C temperature ladders and cycle
             counts (standard files in the tool, status flags kept)
Run: python3 analysis/ch14_yfactor.py -> stdout + ch14_yfactor.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.dont_write_bytecode = True  # do not write __pycache__ into tools/ (outside the volume)
sys.path.insert(0, str(REPO / "tools" / "testlevels" / "src"))
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))

T0 = 290.0
c02 = json.load(open(HERE / "ch02_cascade.json"))
c04 = json.load(open(HERE / "ch04_front_end.json"))


def find(d, *cands):
    """Return the first numeric value whose key path contains all fragments of a candidate."""
    flat = {}
    def walk(x, p=""):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{p}.{k}" if p else k)
        else:
            flat[p] = x
    walk(d)
    for frags in cands:
        for k, v in flat.items():
            if all(f in k for f in frags) and isinstance(v, (int, float)):
                return float(v), k
    raise KeyError(cands)


TSYS_BASE, k1 = find(c02, ("baseline_cable_lna_saw_rfic", "t_sys_k"))
TSYS_LPF, k2 = find(c04, ("lpf", "tsys_with_lpf_k"))
T_ANT = 290.0
R = {"src_tsys_base": k1, "src_tsys_lpf": k2, "T_sys_base_K": TSYS_BASE, "T_sys_lpf_K": TSYS_LPF}


def nf_db(te):
    return 10 * math.log10(1 + te / T0)


def y_factor(te, enr_db, t_cold=T0):
    th = T0 * (1 + 10 ** (enr_db / 10))
    return (th + te) / (t_cold + te)


def te_from_y(y, enr_db, t_cold=T0):
    th = T0 * (1 + 10 ** (enr_db / 10))
    return (th - y * t_cold) / (y - 1)


ENR = 15.0
for tag, tsys in (("base", TSYS_BASE), ("lpf", TSYS_LPF)):
    te = tsys - T_ANT
    y = y_factor(te, ENR)
    R[f"{tag}_Te_K"] = te
    R[f"{tag}_NF_dB"] = nf_db(te)
    R[f"{tag}_Y_lin"] = y
    R[f"{tag}_Y_dB"] = 10 * math.log10(y)
    R[f"{tag}_check_roundtrip_Te_K"] = te_from_y(y, ENR)          # inverse formula
# sensitivities on the LPF configuration (the recommended flight design)
te = TSYS_LPF - T_ANT
y = y_factor(te, ENR)
R["sens_enr_plus0p2_NF_dB"] = nf_db(te_from_y(y, ENR + 0.2))      # true ENR is 0.2 dB higher than assumed? (see text)
R["sens_enr_minus0p2_NF_dB"] = nf_db(te_from_y(y, ENR - 0.2))
R["sens_enr_dNF_per_dB"] = (R["sens_enr_plus0p2_NF_dB"] - R["sens_enr_minus0p2_NF_dB"]) / 0.4
# cold-state temperature 296 K measured but 290 K assumed
y296 = y_factor(te, ENR, t_cold=296.0)
R["sens_tcold_296_assumed290_NF_dB"] = nf_db(te_from_y(y296, ENR, t_cold=T0))
R["sens_tcold_296_corrected_NF_dB"] = nf_db(te_from_y(y296, ENR, t_cold=296.0))
# Y-measurement noise: each state measured with relative std 1/sqrt(B tau)
B, TAU = 25e3, 1.0
sig = 1 / math.sqrt(B * TAU)
R["power_rel_std"] = sig
R["Y_rel_std"] = math.sqrt(2) * sig
rng = np.random.default_rng(1)
n = 200000
ph = (T0 * (1 + 10 ** (ENR / 10)) + te) * (1 + sig * rng.standard_normal(n))
pc = (T0 + te) * (1 + sig * rng.standard_normal(n))
nf_mc = 10 * np.log10(1 + te_from_y(ph / pc, ENR) / T0)
R["mc_NF_std_dB"] = float(nf_mc.std())
# analytic propagation: dTe/dY
dy = 1e-6
dte = (te_from_y(y + dy, ENR) - te_from_y(y - dy, ENR)) / (2 * dy)
R["lin_NF_std_dB"] = abs(10 / math.log(10) * dte / (T0 + te) * y * R["Y_rel_std"])
# limiting case: ENR -> large gives Y -> T_hot/(T0+Te); small ENR makes Y -> 1 and the measurement ill-conditioned
R["Y_dB_enr6_lpf"] = 10 * math.log10(y_factor(te, 6.0))
R["Y_dB_enr25_lpf"] = 10 * math.log10(y_factor(te, 25.0))
# second stage: measuring the LNA output with a spectrum analyser of NF 25 dB [ASSUMPTION] behind 23.7 dB gain
G_FE = 10 ** (23.7 / 10)
T_SA = T0 * (10 ** (25 / 10) - 1)
R["second_stage_contrib_K"] = T_SA / G_FE
R["second_stage_contrib_with_20dB_preamp_K"] = T0 * (10 ** (2.0 / 10) - 1) / G_FE + T_SA / (G_FE * 100)

# verification of IR-RF-01 (T_sys < 400 K) by Y-factor: what the ENR uncertainty does to T_sys
for dd in (0.2, 0.1):
    for sgn, nm in ((+1, "hi"), (-1, "lo")):
        te_x = te_from_y(y, ENR - sgn * dd)          # source actually dd dB weaker/stronger than its label
        R[f"tsys_enr_err_{dd}_{nm}_K"] = te_x + T_ANT
R["tsys_margin_to_400_K"] = 400.0 - TSYS_LPF
R["dTsys_per_dB_enr_K"] = (T0 + te) * math.log(10) / 10
R["enr_unc_for_margin_dB"] = R["tsys_margin_to_400_K"] / R["dTsys_per_dB_enr_K"]
R["tsys_margin_to_420_K"] = 420.0 - TSYS_LPF
# antenna range: far-field distance for the deployed VHF monopole on the 6U body
LAM_AIS = 299_792_458.0 / 161.975e6
D = 0.463 + 0.366
R["ant_D_m"] = D
R["ant_lambda_m"] = LAM_AIS
R["ant_ff_2D2_over_lambda_m"] = 2 * D ** 2 / LAM_AIS
R["ant_ff_10lambda_m"] = 10 * LAM_AIS
R["scale_model_1to5_MHz"] = 5 * 161.975
R["scale_model_1to5_monopole_m"] = 0.4627 / 5
# radar calibration: trihedral corner reflector peak RCS 4 pi a^4 / (3 lambda^2), a = 1 m, 9.65 GHz
LAM_X = 299_792_458.0 / 9.65e9
R["cr_rcs_1m_m2"] = 4 * math.pi * 1.0 ** 4 / (3 * LAM_X ** 2)
R["cr_rcs_1m_dBsm"] = 10 * math.log10(R["cr_rcs_1m_m2"])
R["cr_rcs_0p5m_dBsm"] = 10 * math.log10(4 * math.pi * 0.5 ** 4 / (3 * LAM_X ** 2))

# ------------------------------------------------------------------ problems
# P14.1 NF 1.5 dB with ENR 6 dB
te15 = T0 * (10 ** 0.15 - 1)
R["P1_Te_K"] = te15
R["P1_Y_dB"] = 10 * math.log10(y_factor(te15, 6.0))
R["P1_Y_lin"] = y_factor(te15, 6.0)
# in-orbit noise floor with the antenna: k T_sys B
KB = 1.380649e-23
for tag, tsys in (("base", TSYS_BASE), ("lpf", TSYS_LPF)):
    R[f"floor_{tag}_dBm_25k"] = 10 * math.log10(KB * tsys * 25e3) + 30
# noise floor change if antenna temperature rises to 1000 K (in-orbit RFI/noise check)
R["floor_lpf_Tant1000_rise_dB"] = 10 * math.log10((TSYS_LPF - T_ANT + 1000) / TSYS_LPF)
# internal noise source (CALIBRATE mode): ENR 5 dB injected at LNA input -> floor rise
R["cal_source_enr5_rise_dB"] = 10 * math.log10((TSYS_LPF + T0 * 10 ** 0.5) / TSYS_LPF)

# sensitivity at PER 20 % from the WE14.3 curve (ch14_per_curve.json) on the LPF noise floor
try:
    per = json.load(open(HERE / "ch14_per_curve.json"))
    R["sens_per20_dBm"] = R["floor_lpf_dBm_25k"] + per["cn_for_per_diff_20pct_db"]
    R["sens_per1_dBm"] = R["floor_lpf_dBm_25k"] + per["cn_for_per_diff_1pct_db"]
    R["sens_vs_M2084_minus120_dB"] = R["sens_per20_dBm"] - (-120.0)
    R["horizon_pr_dBm_H1"] = -110.0
    R["horizon_margin_over_sens_dB"] = -110.0 - R["sens_per20_dBm"]
except FileNotFoundError:
    pass

# ------------------------------------------------------------------ TVAC test temperatures (tools/testlevels)
try:
    from c2o_testlevels import thermal as th
    op = th.TempRange.from_c(-20.0, 50.0)
    nonop = th.TempRange.from_c(-30.0, 60.0)
    g = th.gevs_ranges(aft=op)
    e = th.ecss_ranges(op, basis="predicted")
    R["tvac_tool"] = "tools/testlevels c2o_testlevels.thermal"
    R["gevs_ranges_c"] = {k: [round(x, 2) for x in v.c] for k, v in g.ranges.items()}
    R["ecss_ranges_c"] = {k: [round(x, 2) for x in v.c] for k, v in e.ranges.items()}
    R["gevs_confirmed"] = g.confirmed; R["ecss_confirmed"] = e.confirmed
    R["gevs_sources"] = [r.cite() for r in g.rules]
    R["ecss_sources"] = [r.cite() for r in e.rules]
    pf = g["protoflight"]
    R["gevs_pf_margin_to_nonop_K"] = list(th.margins_to(pf, nonop))
    R["ecss_pf_margin_to_nonop_K"] = list(th.margins_to(e["protoflight"], nonop))
    for std, key in (("gevs", "system"), ("gevs", "total_minimum"), ("ecss", "protoflight"), ("ecss", "acceptance")):
        try:
            nc, rule = th.cycles(std, key)
            R[f"cycles_{std}_{key}"] = nc
            R[f"cycles_{std}_{key}_src"] = rule.cite()
        except Exception as ex:  # keep going if a key is absent
            R[f"cycles_{std}_{key}"] = f"n/a ({ex})"
    try:
        dw, rule = th.dwell("gevs", "system")
        R["dwell_gevs_system_h"] = dw / 3600.0
        R["dwell_gevs_system_src"] = rule.cite()
    except Exception as ex:
        R["dwell_gevs_system_h"] = f"n/a ({ex})"
    # campaign duration for the payload test at unit level: ECSS protoflight range, 1 K/min, 2 h dwell + 1 h RF test
    span = pf.span
    cyc = th.cycle_duration_s(span, 1.0 / 60.0, 2 * 3600.0, 1 * 3600.0)
    R["tvac_cycle_h_gevs_pf"] = cyc / 3600.0
except Exception as ex:
    R["tvac_tool"] = f"unavailable: {ex}"

out = json.dumps(R, indent=1, default=str)
(HERE / "ch14_yfactor.json").write_text(out, encoding="utf-8")
print(out)
