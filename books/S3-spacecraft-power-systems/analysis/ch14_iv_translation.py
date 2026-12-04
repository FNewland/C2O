#!/usr/bin/env python3
"""S3 ch. 14 -- WE14.2: from a pulsed-simulator (flasher) measurement of one EOSAT-1
wing to predicted orbit power, with an uncertainty budget (Fig. 14.2).

Wing under test: 2 strings x 18 cells in parallel (EXT-S3-03), cell model of
ch05_cell_model (EXT-S3-01/02/09).  The 'true' wing is the cell model with a current
factor 0.98 for mismatch and interconnects [ASSUMPTION]; the test is synthetic:

  simulator irradiance set by a calibrated reference cell to E_m = 1300 W/m2,
  spectral mismatch factor M = 1.010 (the simulator spectrum gives the test cell 1 %
  more current, relative to the reference cell, than AM0 would) [ASSUMPTION],
  cell temperature 25.0 degC, 120 I-V points with 0.1 % (1 sigma) electrical noise.

Translation to AM0 1361 W/m2, 28 degC (first-principles form):
  I_c = I_m (1361 / E_m) / M + dIsc/dT (28 - 25)
  V_c = V_m + dVoc/dT (28 - 25) - Rs_wing (I_c - I_m)
then orbit prediction with the configuration's chain: power coefficient -0.0020 /K to
65 degC, MPPT 0.97, harness 0.95 (BOL); x 0.9175 at 3-year EOL.

Independent checks: the translated Pmp against the true model at 28 degC (translation
error); the measurement-based delivered power against the configuration value
0.120 m2 x K_BOL (H3.5 / 2) and against ch05 N5.15 (36.93 W).
Outputs: out/ch14_iv_translation.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch05_cell_model as cm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.6g} {unit} {note}"
    print(s)
    lines.append(s)


N_S, N_P = 18, 2
F_ASSY = 0.96
E_M, M_SPEC, T_M = 1300.0, 1.010, 25.0
S0 = 1361.0
rng = np.random.default_rng(20261201)


def wing_iv(cell, scale=1.0, n=120):
    """I-V of N_P parallel strings of N_S identical cells; current scaled."""
    voc = cell.pts[1] * N_S
    v = np.linspace(0, voc, n)
    i = np.array([N_P * scale * F_ASSY * cell.current(vv / N_S) for vv in v])
    return v, i


# true wing at AM0 / 28 C and at 25 C
c28 = cm.cell_at(28.0)
c25 = cm.cell_at(T_M)
v28, i28 = wing_iv(c28)
p28 = v28 * i28
true_pmp28 = p28.max()
rec("true_Pmp_28C_W", true_pmp28, "W", "2 x 18 cells, factor 0.96")
rec("true_Isc_28C_A", i28[0], "A"); rec("true_Voc_28C_V", v28[-1], "V")

# measured: irradiance E_m, mismatch M, 25 C
v_m, i_true25 = wing_iv(c25, scale=(E_M / S0) * M_SPEC)
i_m = i_true25 * (1 + 0.001 * rng.standard_normal(i_true25.size))
v_m = v_m * (1 + 0.001 * rng.standard_normal(v_m.size))
p_m = v_m * i_m
rec("meas_Isc_A", i_m[0], "A"); rec("meas_Pmp_W", p_m.max(), "W")

# translation
dIsc_dT = cm.DJSC_DT * cm.AREA_CM2 * N_P * F_ASSY          # A/K for the wing
dVoc_dT = cm.DVOC_DT * N_S                                  # V/K
Rs_w = c28.Rs * N_S / N_P                                    # wing series resistance (ohm)
i_c = i_m * (S0 / E_M) / M_SPEC + dIsc_dT * (28.0 - T_M)
v_c = v_m + dVoc_dT * (28.0 - T_M) - Rs_w * (i_c - i_m)
p_c = v_c * i_c
k = int(np.argmax(p_c))
# refine the MPP with a parabola through the three highest points
kk = slice(max(k - 3, 0), k + 4)
cf = np.polyfit(v_c[kk], p_c[kk], 2)
v_mp = -cf[1] / (2 * cf[0]); p_mp = np.polyval(cf, v_mp)
rec("corr_Pmp_28C_W", p_mp, "W"); rec("corr_Vmp_28C_V", v_mp, "V")
rec("translation_error_pct", 100 * (p_mp / true_pmp28 - 1), "%", "corrected vs true model")
rec("uncorrected_error_pct", 100 * (p_m.max() / true_pmp28 - 1), "%", "if no correction applied")
rec("dIsc_dT_wing", dIsc_dT * 1e3, "mA/K"); rec("dVoc_dT_wing", dVoc_dT * 1e3, "mV/K"); rec("Rs_wing", Rs_w, "ohm")

# orbit prediction (config chain)
fT = 1 - 0.0020 * (65 - 28)
pred_bol = p_mp * fT * 0.97 * 0.95
pred_eol = pred_bol * 0.9175
cfg_wing = 0.120 * 291.2147
rec("pred_wing_BOL_W", pred_bol, "W", "normal incidence, delivered to the bus")
rec("pred_wing_EOL_W", pred_eol, "W")
rec("config_wing_BOL_W", cfg_wing, "W", "0.120 m2 x K_BOL (H3.5/2)")
rec("pred_over_config", pred_bol / cfg_wing, "")
rec("cell_area_wing_m2", N_S * N_P * cm.AREA_CM2 * 1e-4, "m2")
rec("implied_inherent_factor", pred_bol / (N_S * N_P * cm.AREA_CM2 * 1e-4 * S0 * 0.295 * fT * 0.97 * 0.95), "",
    "vs 0.85 in eps.yaml")

# uncertainty budget (relative, 1 sigma) [ASSUMPTION values, stated in the text]
meas = {"reference cell calibration": 0.010, "spectral mismatch factor": 0.007,
        "irradiance non-uniformity": 0.010, "temperature (1 K)": 0.0020 * 1.0,
        "electrical measurement": 0.002, "repeatability": 0.003}
orbit = {"orbit temperature (10 K)": 0.0020 * 10 / fT, "MPPT x tracking": 0.010, "harness": 0.015}
age = {"3-year age factor": 0.030}
u_meas = math.sqrt(sum(v * v for v in meas.values()))
u_bol = math.sqrt(u_meas ** 2 + sum(v * v for v in orbit.values()))
u_eol = math.sqrt(u_bol ** 2 + sum(v * v for v in age.values()))
for kk2, vv in {**meas, **orbit, **age}.items():
    rec("u_" + kk2.replace(" ", "_"), 100 * vv, "%")
rec("u_meas_pct", 100 * u_meas, "%"); rec("u_bol_pct", 100 * u_bol, "%"); rec("u_eol_pct", 100 * u_eol, "%")
rec("Pmp28_k2_low", p_mp * (1 - 2 * u_meas), "W"); rec("Pmp28_k2_high", p_mp * (1 + 2 * u_meas), "W")
rec("pred_BOL_k2_low", pred_bol * (1 - 2 * u_bol), "W"); rec("pred_BOL_k2_high", pred_bol * (1 + 2 * u_bol), "W")
rec("pred_EOL_k2_low", pred_eol * (1 - 2 * u_eol), "W"); rec("pred_EOL_k2_high", pred_eol * (1 + 2 * u_eol), "W")
rec("config_wing_EOL_W", cfg_wing * 0.9175, "W")
# second route: N5.15 from ch05 (36-cell wing at 65 C after 0.97 x 0.95) scaled by assembly factor
rec("ch05_N5_15_x_F_ASSY", 36.93 * F_ASSY, "W", "second route: ch05 N5.15 (36.93 W, no assembly loss) x 0.96")
# sensitivity: what if M were ignored
rec("err_if_M_ignored_pct", 100 * (M_SPEC - 1), "%", "first order")

json.dump({"numbers": out, "curves": {"v_m": v_m.tolist(), "i_m": i_m.tolist(), "v_c": v_c.tolist(),
                                      "i_c": i_c.tolist(), "v_true": v28.tolist(), "i_true": i28.tolist(),
                                      "u_meas": u_meas}}, open(OUT / "ch14_iv_translation.json", "w"), indent=1)
(OUT / "ch14_iv_translation.log").write_text("\n".join(lines) + "\n")
