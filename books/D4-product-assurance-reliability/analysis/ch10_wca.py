#!/usr/bin/env python3
"""D4 Chapter 10 -- worst-case analysis (WCA) of the bus-voltage telemetry chain.

Circuit (Chapter 10 design, ASSUMPTION A10-4): resistive divider R1 = 340 kohm (top), R2 = 25.5 kohm
(bottom) feeding a 12-bit ADC with a 2.500 V reference. Full scale 35.83 V, above the 34.0 V
over-voltage flag (simulation.yaml eps.bus_protection.ov_v).
Tolerance budget (ASSUMPTION A10-5, typical of MIL-PRF-55342-class thin-film parts and a precision
reference; to be replaced by the selected parts' data sheets):
  resistor initial +-0.10 %; TCR +-25 ppm/K over -20..+60 C about 25 C (OBC alarm band, tcs.yaml);
  resistor end-of-life drift (ageing + radiation) +-0.10 %;
  reference initial +-0.20 %; tempco +-10 ppm/K; end-of-life drift +-0.05 %;
  ADC INL +-2 LSB and quantisation +-0.5 LSB.
Methods: extreme-value analysis (EVA), root-sum-square (RSS, each term uniform, 3 sigma) and Monte
Carlo (uniform draws, 200 000 samples, seed 20261201). Check: EVA bounds the Monte Carlo extremes,
and RSS 3-sigma lies between the Monte Carlo 99.73 % interval and EVA.
Result is expressed in bus volts and in battery state of charge via the linear OCV slope of
eps.yaml (33.6-24.0 V over 100 %).
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
tcs = yaml.safe_load((CFG / "subsystems" / "tcs.yaml").read_text(encoding="utf-8"))
sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))["eps"]
bp = sim["bus_protection"]
R = {}

R1, R2, VREF, NBIT = 340e3, 25.5e3, 2.500, 12
k = R2 / (R1 + R2)
LSB_bus = VREF / 2 ** NBIT / k
t_lo, t_hi = tcs["event_thresholds"]["temperature_alarm"]["obc"]
dT = max(25.0 - t_lo, t_hi - 25.0)
res_tol = 0.0010 + 25e-6 * dT + 0.0010          # per resistor, fractional, worst case
ref_tol = 0.0020 + 10e-6 * dT + 0.0005
adc_lsb = 2.0 + 0.5
R.update({"k": round(k, 6), "full_scale_V": round(VREF / k, 2), "lsb_bus_mV": round(LSB_bus * 1e3, 2),
          "dT_K": dT, "res_tol_pct": round(res_tol * 100, 4), "ref_tol_pct": round(ref_tol * 100, 4)})

def reading(vbus, e1, e2, er, eadc):
    kk = R2 * (1 + e2) / (R1 * (1 + e1) + R2 * (1 + e2))
    vadc = vbus * kk / (VREF * (1 + er)) * VREF            # ADC compares against its own reference
    code = vadc / (VREF / 2 ** NBIT) + eadc
    return code * (VREF / 2 ** NBIT) / k                    # ground converts with the nominal k

def analyse(vbus):
    out = {}
    # EVA: corners
    corners = [reading(vbus, a * res_tol, b * res_tol, c * ref_tol, d * adc_lsb)
               for a in (-1, 1) for b in (-1, 1) for c in (-1, 1) for d in (-1, 1)]
    out["eva_low"] = min(corners) - vbus; out["eva_high"] = max(corners) - vbus
    # RSS of linearised sensitivities, uniform terms -> sigma = a/sqrt(3)
    s_res = (1 - k) * vbus * res_tol          # each resistor
    s_ref = vbus * ref_tol
    s_adc = adc_lsb * LSB_bus
    sig = np.sqrt(2 * (s_res / np.sqrt(3)) ** 2 + (s_ref / np.sqrt(3)) ** 2 + (s_adc / np.sqrt(3)) ** 2)
    out["rss_3sigma"] = 3 * sig
    rng = np.random.default_rng(20261201)
    n = 200_000
    e1 = rng.uniform(-res_tol, res_tol, n); e2 = rng.uniform(-res_tol, res_tol, n)
    er = rng.uniform(-ref_tol, ref_tol, n); ea = rng.uniform(-adc_lsb, adc_lsb, n)
    err = reading(vbus, e1, e2, er, ea) - vbus
    out["mc_mean"] = float(err.mean()); out["mc_std"] = float(err.std())
    out["mc_p00135"], out["mc_p99865"] = (float(x) for x in np.percentile(err, [0.135, 99.865]))
    out["mc_min"], out["mc_max"] = float(err.min()), float(err.max())
    out["_samples"] = err
    return out

for name, v in (("cascade", bp["cascade_v"]), ("aocs_safe", bp["aocs_safe_v"]), ("nominal", eps["battery"]["voltage_nom"]), ("ov", bp["ov_v"])):
    a = analyse(v)
    R[f"{name}_V"] = v
    for kk in ("eva_low", "eva_high", "rss_3sigma", "mc_std", "mc_p00135", "mc_p99865", "mc_min", "mc_max"):
        R[f"{name}_{kk}_V"] = round(a[kk], 3)
    if name == "aocs_safe":
        np.save(HERE / "data" / "ch10_wca_samples.npy", a["_samples"][:50_000])
slope = (eps["battery"]["soc_100_v"] - eps["battery"]["soc_0_v"]) / 100.0
R["gap_aocs_cascade_V"] = round(bp["aocs_safe_v"] - bp["cascade_v"], 2)
R["eva_halfwidth_at_aocs_V"] = round(max(-R["aocs_safe_eva_low_V"], R["aocs_safe_eva_high_V"]), 3)
R["eva_halfwidth_at_aocs_soc_pct"] = round(R["eva_halfwidth_at_aocs_V"] / slope, 1)
R["rss_at_aocs_soc_pct"] = round(R["aocs_safe_rss_3sigma_V"] / slope, 1)
# random (non-common) part only: when both thresholds read the same channel, gain errors are common;
# only the ADC noise/INL term differs between two readings -> 2 x adc term
R["uncommon_error_two_readings_V"] = round(2 * adc_lsb * LSB_bus, 3)
# checks
R["check_eva_bounds_mc"] = bool(R["aocs_safe_eva_low_V"] <= R["aocs_safe_mc_min_V"] and R["aocs_safe_mc_max_V"] <= R["aocs_safe_eva_high_V"])
R["check_rss_between"] = bool(R["aocs_safe_mc_p99865_V"] <= R["aocs_safe_rss_3sigma_V"] + 1e-9 <= R["aocs_safe_eva_high_V"] + 1e-9)


# ---- Problem 10.3 variant: 1 % resistors, 100 ppm/K, 0.5 % EOL drift ----------------------
res_tol_save = res_tol
res_tol = 0.01 + 100e-6 * dT + 0.005
a = analyse(bp["aocs_safe_v"])
R["p10_3_res_tol_pct"] = round(res_tol * 100, 3)
R["p10_3_eva_halfwidth_V"] = round(max(-a["eva_low"], a["eva_high"]), 3)
R["p10_3_eva_halfwidth_soc_pct"] = round(R["p10_3_eva_halfwidth_V"] / slope, 1)
res_tol = res_tol_save

if __name__ == "__main__":
    print(json.dumps(R, indent=1) if "--json" in sys.argv else "\n".join(f"{k}: {v}" for k, v in R.items()))
