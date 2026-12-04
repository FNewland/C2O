#!/usr/bin/env python3
"""S3 ch. 6 -- equivalent-circuit cell model from open data and the datasheet (WE6.1).

Data: NASA PCoE Battery Data Set (Saha & Goebel 2007), cell B0005, first
discharge (2 A constant current, 24 C ambient, cut-off 2.7 V) and the first EIS
record (Re, Rct).  The zip is downloaded by the user from the PCoE repository
(SOURCES.md key PCoE-battery) and unpacked; pass the path to B0005.mat with
--b0005 or set PCOE_B0005.  Default path: /tmp/pcoe/5. Battery Data Set/fy08/B0005.mat

Method
  1. R0 + 1 RC fitted to the voltage relaxation after the discharge cut-off
     (least squares on V(t) = Vinf - V1 exp(-t/tau)).
  2. Second route for the total resistance: the step at the start of discharge
     (one 18 s sample) and the EIS Re + Rct.
  3. Pseudo-OCV curve OCV(SoC) = V + I (R0 + R1) along the 2 A discharge, with SoC
     by coulomb counting; normalised shape used for the EOSAT-1 cell.
  4. EOSAT-1 cell (GomSpace 3500 mAh, GS-cell): OCV shape scaled to 4.2 V full and
     the datasheet minimum 2.5 V, R0 = 40 mOhm (1 kHz datasheet bound, EXT-S3-05)
     and R1 = 25 mOhm, tau = fitted [ASSUMPTION: same RC time constant as B0005;
     R1 scaled with R0 in the B0005 ratio].  Check: predicted capacity to 2.95 V
     at 1.5 A against the datasheet 3100 of 3500 mAh.

Writes analysis/out/ch06_cell_fit.json (numbers + curves for Figs 6.2, 6.3).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import brentq, curve_fit

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--b0005", default=os.environ.get(
    "PCOE_B0005", "/tmp/pcoe/5. Battery Data Set/fy08/B0005.mat"))
args, _ = ap.parse_known_args()

out, curves = {}, {}


def rec(k, v, unit, note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    print(f"{k:<40s} {v:>11.5g} {unit:<6s} {note}")


m = loadmat(args.b0005, simplify_cells=True)
cyc = m["B0005"]["cycle"]
dis = [c for c in cyc if c["type"] == "discharge"]
imp = [c for c in cyc if c["type"] == "impedance"]
d = dis[0]["data"]
t = np.asarray(d["Time"], float)
v = np.asarray(d["Voltage_measured"], float)
i = -np.asarray(d["Current_measured"], float)          # discharge positive
on = i > 1.0
k_on, k_off = int(np.argmax(on)), int(len(i) - np.argmax(on[::-1]))  # first loaded, first unloaded
I = float(np.mean(i[on]))
rec("b0005_I_A", I, "A")
rec("b0005_capacity_Ah", d["Capacity"], "Ah", "to 2.7 V (PCoE field)")

# 1. relaxation after cut-off
tr = t[k_off:] - t[k_off - 1]
vr = v[k_off:]
f = lambda x, vinf, v1, tau: vinf - v1 * np.exp(-x / tau)
(vinf, v1, tau), _ = curve_fit(f, tr, vr, p0=(3.3, 0.3, 100.0))
v0p = vinf - v1                                       # model voltage at the instant of cut-off
R0_end = (v0p - v[k_off - 1]) / I
R1_end = v1 / I
rec("relax_tau_s", tau, "s")
rec("relax_R0_ohm", R0_end, "ohm", "end of discharge, low SoC")
rec("relax_R1_ohm", R1_end, "ohm")
resid = vr - f(tr, vinf, v1, tau)
rec("relax_rms_resid_mV", 1e3 * np.sqrt(np.mean(resid ** 2)), "mV")
curves["relax"] = {"t": tr.tolist(), "v": vr.tolist(), "fit": f(tr, vinf, v1, tau).tolist(),
                   "t_cut": float(t[k_off - 1]), "v_cut": float(v[k_off - 1])}

# 2. start step and EIS
R_step = (v[k_on - 1] - v[k_on]) / I
dt_step = t[k_on] - t[k_on - 1]
rec("start_step_R_ohm", R_step, "ohm", f"one sample, {dt_step:.1f} s")
Re, Rct = float(imp[0]["data"]["Re"]), float(imp[0]["data"]["Rct"])
rec("eis_Re_ohm", Re, "ohm")
rec("eis_Rct_ohm", Rct, "ohm")
rec("eis_Re_plus_Rct_ohm", Re + Rct, "ohm")
# 1-RC prediction of the start step after dt_step at full SoC, with EIS values
# full-charge ECM for the start of discharge: Re + Rct act within one sample;
# a slow RC (tau from the relaxation fit) of unknown resistance Rs_full plus
# the OCV slope dOCV/dt (from the pseudo-OCV curve below) -- Rs_full fitted to
# the first 10 loaded samples.
ts = t[k_on:k_on + 10] - t[k_on - 1]
vs = v[k_on:k_on + 10]
# 3. pseudo-OCV shape
q = np.concatenate([[0], np.cumsum(0.5 * (i[1:] + i[:-1]) * np.diff(t))]) / 3600.0
sel = np.arange(k_on, k_off)
Qtot = q[k_off - 1]
soc = 1 - q[sel] / Qtot
ocv = v[sel] + I * (Re + Rct)
order = np.argsort(soc)
soc_s, ocv_s = soc[order], ocv[order]
# normalised shape u(s) in [0,1]
u = (ocv_s - ocv_s[0]) / (ocv_s[-1] - ocv_s[0])
rec("b0005_pseudoOCV_full_V", ocv_s[-1], "V")
rec("b0005_pseudoOCV_empty_V", ocv_s[0], "V")

# slope of the pseudo-OCV with time near full charge (first 10 loaded samples)
v_rest = float(v[k_on - 1])
# A free slow-RC resistance fits to a small negative value at this 18 s
# sampling (not resolvable), so it is fixed at zero and only the OCV slope k is fitted.
mdl = lambda x, k: v_rest - I * (Re + Rct) + k * x
(docv_dt,), _ = curve_fit(mdl, ts, vs, p0=(-1e-4,))
Rs_full = 0.0
rec("b0005_dOCV_dt_full_V_per_s", docv_dt, "V/s", "fitted OCV slope")
# check: coulomb-counted slope dOCV/dt = dOCV/dSoC x dSoC/dt from the pseudo-OCV between 90 and 100 % SoC
m90 = soc_s > 0.9
slope_soc = float(np.polyfit(soc_s[m90], ocv_s[m90], 1)[0])
rec("b0005_dOCV_dt_check_V_per_s", -slope_soc * I / (Qtot * 3600), "V/s", "pseudo-OCV slope 90-100 % x I/Q")
rec("start_fit_rms_mV", 1e3 * float(np.sqrt(np.mean((vs - mdl(ts, docv_dt)) ** 2))), "mV")
tt = np.linspace(0, ts[-1], 200)
curves["start"] = {"t": (t[:k_on + 10] - t[k_on - 1]).tolist(), "v": v[:k_on + 10].tolist(),
                   "tm": [-18.9, 0.0] + tt.tolist(),
                   "model": [v_rest, v_rest] + mdl(tt, docv_dt).tolist()}

# 4. Transfer to the EOSAT-1 cell (GomSpace 3500 mAh).  The B0005 pseudo-OCV
# curve, shifted so that full charge is 4.20 V, with two values of the DC
# resistance: R_lo = 40 mOhm (the datasheet 1 kHz bound, EXT-S3-05) and R_hi =
# 40 mOhm x (Re + Rct)/Re of B0005.  Check against the datasheet: capacity to
# 2.95 V at 1.5 A must be 3100 of 3500 mAh (88.6 %), and the mean OCV 3.6 V.
I_DS, C_NOM = 1.5, 3.5
shift = 4.20 - ocv_s[-1]
ocv_gs = lambda s: np.interp(s, soc_s, ocv_s + shift)
ss = np.linspace(0, 1, 2001)
R_lo = 0.040
R_hi = 0.040 * (Re + Rct) / Re
rec("gs_R_lo_cell_ohm", R_lo, "ohm", "EXT-S3-05, 1 kHz bound")
rec("gs_R_hi_cell_ohm", R_hi, "ohm", "B0005 ratio (Re+Rct)/Re")
rec("gs_R_lo_pack_ohm", 8 * R_lo, "ohm")
rec("gs_R_hi_pack_ohm", 8 * R_hi, "ohm")
for tag, R in (("lo", R_lo), ("hi", R_hi)):
    vload = ocv_gs(ss) - I_DS * R
    # capacity delivered between full and 2.95 V, relative to full and the curve end
    s295 = ss[np.argmax(vload >= 2.95)] if vload[0] < 2.95 else 0.0
    rec(f"gs_frac_above_2p95_{tag}", 1 - s295, "", "datasheet 0.886")
rec("gs_mean_OCV_V", float(np.mean(ocv_gs(ss))), "V", "datasheet nominal 3.6 V")
rec("gs_OCV_at_empty_V", float(ocv_gs(0.0)), "V")
# sag of the 8S pack at the nominal eclipse current (22.9 W at 28.8 V)
I_ecl = 22.9 / 28.8
rec("pack_I_nominal_A", I_ecl, "A")
for tag, R in (("cfg", 0.05), ("lo", 8 * R_lo), ("hi", 8 * R_hi)):
    rec(f"pack_sag_nominal_{tag}_V", I_ecl * R, "V")
    rec(f"pack_I2R_nominal_{tag}_W", I_ecl ** 2 * R, "W")
curves["ocv_gs"] = {"soc": ss.tolist(), "ocv": ocv_gs(ss).tolist()}
curves["b0005_soc"] = soc_s.tolist()
curves["b0005_ocv"] = ocv_s.tolist()
# capacity fade of B0005 (100 % DoD, 2 A, 24 C)
caps = np.array([c["data"]["Capacity"] for c in dis])
n80 = int(np.argmax(caps < 0.8 * caps[0])) + 1
rec("b0005_cycles_to_80pct", n80, "cycles", "first discharge below 80 % of first capacity")
rec("b0005_final_cap_frac", caps[-1] / caps[0], "", f"after {len(caps)} cycles")
curves["b0005_caps"] = caps.tolist()

json.dump({"numbers": out, "curves": curves}, open(HERE / "out" / "ch06_cell_fit.json", "w"), indent=1)
