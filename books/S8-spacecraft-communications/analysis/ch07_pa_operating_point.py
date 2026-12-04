#!/usr/bin/env python3
"""S8 Chapter 7: PA linearity, back-off and efficiency.

PA model [ASSUMPTION, illustrative SSPA]: Rapp AM/AM with smoothness p = 2,
AM/PM phi(r) = phi_s * 2 r^2 / (1 + r^2) with phi_s = 8 deg at the saturation
input (r = A_in / A_sat). Both are standard behavioural forms; the parameters are
chosen to look like a GaAs/GaN S-band SSPA and are not taken from a datasheet.

Computes:
  * output P1dB relative to Psat (route 1 root find; route 2: small-signal limit
    check that gain -> 1 as r -> 0);
  * QPSK and OQPSK (SRRC alpha 0.35, 8 samples/symbol, generated here) through the
    PA at a sweep of input back-off: output back-off (OBO), adjacent-channel power
    ratio (ACPR, adjacent channel of the same width), EVM;
  * ACPR through an ideal hard limiter (fully saturated PA) and minimum envelope;
  * peak-to-average power ratio of each waveform (99.99 % level and peak);
  * OBO needed for ACPR <= -30 dBc for each waveform;
  * ideal class A and class B efficiency at that OBO, relative to saturation
    (closed forms 0.5 Pout/Psat and (pi/4) sqrt(Pout/Psat)), and the EOSAT-1 PA
    efficiency at 2.0 W RF / 11 W DC (S2) with the breakdown of E9.
Run: python3 analysis/ch07_pa_operating_point.py  (writes ch07_pa_operating_point.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import brentq

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
P_RAPP, PHI_S = 2.0, math.radians(8.0)
ALPHA, SPS, NSYM = 0.35, 8, 40000
# EOSAT-1 transmit-chain DC breakdown at 2.0 W RF / 11 W DC [ASSUMPTION, E9 basis]
DC_EXCITER, DC_DRIVER, DC_FINAL = 2.0, 1.0, 8.0


def rapp(a):
    return a / (1 + a ** (2 * P_RAPP)) ** (1 / (2 * P_RAPP))


def ampm(a):
    return PHI_S * 2 * a ** 2 / (1 + a ** 2)


def pa(x):
    a = np.abs(x)
    return rapp(a) * np.exp(1j * (np.angle(x) + ampm(a)))


def srrc(alpha, sps, span=12):
    t = np.arange(-span * sps, span * sps + 1) / sps
    h = np.zeros_like(t)
    for i, ti in enumerate(t):
        if abs(ti) < 1e-12:
            h[i] = 1 - alpha + 4 * alpha / math.pi
        elif abs(abs(ti) - 1 / (4 * alpha)) < 1e-9:
            h[i] = alpha / math.sqrt(2) * ((1 + 2 / math.pi) * math.sin(math.pi / (4 * alpha))
                                           + (1 - 2 / math.pi) * math.cos(math.pi / (4 * alpha)))
        else:
            h[i] = (math.sin(math.pi * ti * (1 - alpha)) + 4 * alpha * ti * math.cos(math.pi * ti * (1 + alpha))) / \
                   (math.pi * ti * (1 - (4 * alpha * ti) ** 2))
    return h / math.sqrt(np.sum(h ** 2))


def waveform(kind, rng):
    i = rng.choice([-1.0, 1.0], NSYM)
    q = rng.choice([-1.0, 1.0], NSYM)
    h = srrc(ALPHA, SPS)
    up_i = np.zeros(NSYM * SPS); up_i[::SPS] = i
    up_q = np.zeros(NSYM * SPS); up_q[::SPS] = q
    if kind == "OQPSK":
        up_q = np.roll(up_q, SPS // 2)
    x = np.convolve(up_i, h, "same") + 1j * np.convolve(up_q, h, "same")
    x = x[200 * SPS:-200 * SPS]
    return x / np.sqrt(np.mean(np.abs(x) ** 2))


def psd(x):
    n = 4096
    seg = len(x) // n
    w = np.hanning(n)
    acc = np.zeros(n)
    for k in range(seg):
        acc += np.abs(np.fft.fftshift(np.fft.fft(x[k * n:(k + 1) * n] * w))) ** 2
    f = np.fft.fftshift(np.fft.fftfreq(n, d=1 / SPS))     # in units of symbol rate
    return f, acc / seg


def acpr(x):
    f, p = psd(x)
    half = (1 + ALPHA) / 2
    main = p[np.abs(f) <= half].sum()
    adj = p[(f > half) & (f <= 3 * half)].sum()
    return 10 * math.log10(adj / main)


def evm(x_in, y):
    g = np.vdot(x_in, y) / np.vdot(x_in, x_in)
    e = y - g * x_in
    return math.sqrt(np.mean(np.abs(e) ** 2) / np.mean(np.abs(g * x_in) ** 2))


def main():
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    eps = yaml.safe_load(open(CFG / "subsystems" / "eps.yaml", encoding="utf-8"))
    r = {}
    # P1dB
    gain_db = lambda a: 20 * math.log10(rapp(a) / a)
    a1 = brentq(lambda a: gain_db(a) + 1.0, 0.05, 3.0)
    r["p1db_in_rel_sat_db"] = 20 * math.log10(a1)
    r["p1db_out_rel_psat_db"] = 20 * math.log10(rapp(a1))
    r["small_signal_gain_check"] = rapp(1e-4) / 1e-4
    r["ampm_at_p1db_deg"] = math.degrees(ampm(a1))

    rng = np.random.default_rng(7)
    sweep = {}
    for kind in ("QPSK", "OQPSK"):
        x = waveform(kind, rng)
        pw = np.abs(x) ** 2
        r[f"papr_peak_{kind}_db"] = 10 * math.log10(pw.max())
        r[f"papr_9999_{kind}_db"] = 10 * math.log10(np.quantile(pw, 0.9999))
        r[f"acpr_linear_{kind}_db"] = acpr(x)
        r[f"acpr_hardlimit_{kind}_db"] = acpr(x / np.abs(x))     # ideal limiter, fully saturated PA
        r[f"min_envelope_{kind}"] = float(np.abs(x).min())
        r[f"frac_env_below_0p2_{kind}"] = float((np.abs(x) < 0.2).mean())
        rows = []
        for ibo in np.arange(-2.0, 14.01, 0.5):
            scale = 10 ** (-ibo / 20)
            y = pa(x * scale)
            obo = -10 * math.log10(np.mean(np.abs(y) ** 2))   # Psat_out = 1
            rows.append({"ibo": float(ibo), "obo": obo, "acpr": acpr(y), "evm_pct": 100 * evm(x, y)})
        sweep[kind] = rows
        # OBO for ACPR -30 dBc
        obos = np.array([q["obo"] for q in rows]); ac = np.array([q["acpr"] for q in rows])
        order = np.argsort(obos)
        r[f"obo_for_acpr30_{kind}_db"] = float(np.interp(-30.0, ac[order][::-1], obos[order][::-1])) \
            if ac.max() > -30 > ac.min() else None
        ib = np.array([q["ibo"] for q in rows])
        r[f"ibo_for_acpr30_{kind}_db"] = float(np.interp(-30.0, ac[::-1], ib[::-1]))
    r["sweep"] = sweep
    # efficiency at the QPSK and OQPSK operating points
    for kind in ("QPSK", "OQPSK"):
        obo = r[f"obo_for_acpr30_{kind}_db"]
        rel = 10 ** (-obo / 10)
        r[f"eta_classA_rel_{kind}"] = 0.5 * rel
        r[f"eta_classB_rel_{kind}"] = math.pi / 4 * math.sqrt(rel)
    # efficiency curves for the figure
    pr = np.linspace(0.001, 1, 200)
    r["eff_curve_pout_rel"] = pr.tolist()
    r["eff_curve_A"] = (0.5 * pr).tolist()
    r["eff_curve_B"] = (math.pi / 4 * np.sqrt(pr)).tolist()

    # EOSAT-1 numbers
    p_rf = ttc["pa_ref_power_w"]
    dc_hi, dc_lo = eps["transponder_hi_power_w"], eps["transponder_power_w"]
    r["eosat_eff_total"] = p_rf / dc_hi
    r["eosat_heat_w"] = dc_hi - p_rf
    r["eosat_eff_final_stage"] = p_rf / DC_FINAL
    r["eosat_final_dissipation_w"] = DC_FINAL - p_rf
    r["eosat_breakdown_sum_w"] = DC_EXCITER + DC_DRIVER + DC_FINAL
    r["eff_implied_5W_level"] = ttc["pa_max_power_w"] / dc_hi
    r["eff_implied_low_level_on_5W"] = ttc["pa_low_power_w"] / dc_lo
    r["eff_implied_nominal_on_5W"] = ttc["pa_nominal_power_w"] / dc_lo
    r["eff_implied_eps_comment_0p5W"] = 0.5 / dc_lo
    r["eirp_levels_dbw"] = {k: 10 * math.log10(ttc[k]) + ttc["sc_gain_dbi"]
                           for k in ("pa_low_power_w", "pa_nominal_power_w", "pa_max_power_w")}
    r["final_dc_at_5W_and_25pct"] = ttc["pa_max_power_w"] / 0.25
    r["tx_dc_at_5W_and_25pct_final"] = ttc["pa_max_power_w"] / 0.25 + DC_EXCITER + DC_DRIVER

    json.dump(r, open(OUT, "w"), indent=1)
    for k, v in r.items():
        if isinstance(v, float):
            print(f"{k:36s} {v:9.3f}")
    for kind in ("QPSK", "OQPSK"):
        for q in sweep[kind][::4]:
            print(f"  {kind:5s} IBO {q['ibo']:5.1f} OBO {q['obo']:5.2f} ACPR {q['acpr']:6.1f} EVM {q['evm_pct']:5.1f} %")
    print(r["eirp_levels_dbw"])


if __name__ == "__main__":
    main()
