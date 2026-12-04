#!/usr/bin/env python3
"""S8 Chapter 5: coding gain of the EOSAT-1 TM codes, computed two ways.

Computes, at a decoded bit error rate of 1e-5 (the ttc.yaml design point):

  * uncoded BPSK/QPSK required Eb/N0 (closed form, Q function);
  * CCSDS r = 1/2, K = 7 convolutional code with soft-decision Viterbi decoding:
      route 1  union bound from the code's distance spectrum;
      route 2  Monte Carlo with a soft-decision Viterbi decoder written here;
  * RS(255,223) alone with hard-decision decoding on BPSK/QPSK (the HIGH rung):
      bounded-distance decoder formula, independent byte errors;
  * concatenated RS(255,223) + conv (the SAFE and LOW rungs), ideal interleaving:
      byte error rate after Viterbi measured by Monte Carlo, then the RS formula;
  * binary-input AWGN capacity limits for r = 1/2, r = 0.437 and r = 0.874, the
    floor any CCSDS code (turbo, LDPC) can approach.

and compares the resulting coding gains with ttc.yaml's coding_gain_db
(7.5 dB CONV_RS, 6.0 dB RS).

Independent checks recorded in NUMBERS_ch05.md:
  * union bound and Monte Carlo agree where both are valid (BER <= 1e-3);
  * the RS-only result is checked at the limit p -> 0 against the leading term;
  * the uncoded value reproduces NUMBERS.md N2 check (3): 9.6 dB -> 9.7e-6.

Run: python3 analysis/ch05_coding_gain.py   (writes ch05_coding_gain.json)
numpy + scipy + PyYAML. Seeded, so the Monte Carlo numbers are reproducible.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import brentq
from scipy.special import erfc, comb

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")

TARGET = 1e-5
R_RS = 223.0 / 255.0
R_CONV = 0.5
# Information-weight spectrum c_d of the (171,133) K = 7 r = 1/2 code,
# d = 10, 12, ..., 20 (free distance 10). Standard published values used in
# every union-bound treatment of this code; checked here against Monte Carlo.
SPECTRUM = {10: 36, 12: 211, 14: 1404, 16: 11633, 18: 77433, 20: 502690}


def qfunc(x):
    return 0.5 * erfc(np.asarray(x) / math.sqrt(2.0))


def db2lin(x):
    return 10.0 ** (np.asarray(x) / 10.0)


# ---------------------------------------------------------------- uncoded
def ber_uncoded(ebn0_db):
    return qfunc(np.sqrt(2.0 * db2lin(ebn0_db)))


# ---------------------------------------------------------------- conv: union bound
def ber_conv_union(ebn0_db):
    g = db2lin(ebn0_db)
    return sum(c * qfunc(np.sqrt(2.0 * d * R_CONV * g)) for d, c in SPECTRUM.items())


def ber_conv_union_hard(ebn0_db):
    """Union bound with hard decisions: pairwise error P_d on a BSC (even d)."""
    p = float(qfunc(math.sqrt(2.0 * R_CONV * db2lin(ebn0_db))))
    tot = 0.0
    for d, c in SPECTRUM.items():
        pd = sum(comb(d, k) * p ** k * (1 - p) ** (d - k) for k in range(d // 2 + 1, d + 1))
        pd += 0.5 * comb(d, d // 2) * p ** (d // 2) * (1 - p) ** (d // 2)
        tot += c * pd
    return tot


# ---------------------------------------------------------------- conv: Monte Carlo
G1, G2, K = 0o171, 0o133, 7


def _parity(x):
    x ^= x >> 4
    x ^= x >> 2
    x ^= x >> 1
    return x & 1


_OUT = np.array([[_parity(r & G1), _parity(r & G2)] for r in range(128)], dtype=np.int8)


def conv_encode(bits):
    reg = 0
    out = np.empty(2 * (len(bits) + K - 1), dtype=np.int8)
    for i, b in enumerate(np.concatenate([bits, np.zeros(K - 1, dtype=np.int8)])):
        reg = ((reg << 1) | int(b)) & 0x7F
        out[2 * i], out[2 * i + 1] = _OUT[reg]
    return out


# predecessor tables for the 64-state trellis
_NS = np.arange(64)
_REG0 = _NS            # register value when the bit leaving was 0
_REG1 = _NS | 0x40     # ... was 1
_PREV0 = _REG0 >> 1
_PREV1 = _REG1 >> 1
_S0 = 1 - 2 * _OUT[_REG0]   # expected +-1 symbols on each branch
_S1 = 1 - 2 * _OUT[_REG1]


def viterbi_soft(y, n_info):
    """Soft-decision Viterbi (max correlation), terminated trellis."""
    n = len(y) // 2
    pm = np.full(64, -1e18)
    pm[0] = 0.0
    dec = np.empty((n, 64), dtype=np.uint8)
    for t in range(n):
        y0, y1 = y[2 * t], y[2 * t + 1]
        m0 = pm[_PREV0] + y0 * _S0[:, 0] + y1 * _S0[:, 1]
        m1 = pm[_PREV1] + y0 * _S1[:, 0] + y1 * _S1[:, 1]
        choose1 = m1 > m0
        dec[t] = choose1
        pm = np.where(choose1, m1, m0)
    state = 0
    bits = np.empty(n, dtype=np.int8)
    for t in range(n - 1, -1, -1):
        bits[t] = state & 1
        state = (_PREV1[state] if dec[t, state] else _PREV0[state])
    return bits[:n_info]


def conv_monte_carlo(ebn0_db, n_bits, rng, n_frames=1):
    """Return bit error rate, byte error rate and mean bit errors per bad byte."""
    tot_bits = tot_err = tot_bytes = tot_bad_bytes = bits_in_bad = 0
    for _ in range(n_frames):
        info = rng.integers(0, 2, n_bits, dtype=np.int8)
        code = conv_encode(info)
        es_n0 = R_CONV * db2lin(ebn0_db)
        sigma = math.sqrt(1.0 / (2.0 * es_n0))
        y = (1 - 2 * code) + sigma * rng.standard_normal(len(code))
        dec = viterbi_soft(y, n_bits)
        err = dec != info
        tot_bits += n_bits
        tot_err += int(err.sum())
        nb = n_bits // 8
        eb = err[: nb * 8].reshape(nb, 8)
        bad = eb.any(axis=1)
        tot_bytes += nb
        tot_bad_bytes += int(bad.sum())
        bits_in_bad += int(eb[bad].sum())
    ber = tot_err / tot_bits
    byte_er = tot_bad_bytes / tot_bytes
    per_bad = bits_in_bad / tot_bad_bytes if tot_bad_bytes else float("nan")
    return ber, byte_er, per_bad, tot_err


# ---------------------------------------------------------------- RS(255,223)
N_RS, T_RS = 255, 16


def rs_symbol_error_out(ps):
    """Decoded symbol error rate of a bounded-distance t = 16 decoder,
    independent symbol errors (i errors in a failed word are left in place)."""
    ps = float(ps)
    i = np.arange(T_RS + 1, N_RS + 1)
    terms = (i / N_RS) * comb(N_RS, i) * ps ** i * (1.0 - ps) ** (N_RS - i)
    return float(terms.sum())


def ber_rs_only(ebn0_db):
    """RS(255,223), hard-decision BPSK/QPSK, Eb/N0 per information bit."""
    p = float(qfunc(math.sqrt(2.0 * R_RS * db2lin(ebn0_db))))
    ps = 1.0 - (1.0 - p) ** 8
    return rs_symbol_error_out(ps) * (p / ps) if ps > 0 else 0.0


# ---------------------------------------------------------------- capacity
def biawgn_capacity(es_n0):
    """Capacity (bit/channel use) of binary-input AWGN at Es/N0 (linear)."""
    sigma2 = 1.0 / (2.0 * es_n0)
    x, w = np.polynomial.hermite.hermgauss(80)
    y = 1.0 + math.sqrt(2.0 * sigma2) * x   # y given +1 sent
    integrand = np.log2(1.0 + np.exp(-2.0 * y / sigma2))
    return 1.0 - float((w * integrand).sum() / math.sqrt(math.pi))


def capacity_limit_db(rate):
    f = lambda e: biawgn_capacity(rate * db2lin(e)) - rate
    return brentq(f, -3.0, 10.0)


def solve(fun, lo, hi, target=TARGET):
    return brentq(lambda e: math.log10(max(fun(e), 1e-300)) - math.log10(target), lo, hi)


def main():
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}
    req_unc_cfg = ttc["required_eb_n0_db"]

    res = {}
    e_unc = solve(lambda e: float(ber_uncoded(e)), 5, 15)
    res["uncoded_req_db"] = e_unc
    res["uncoded_ber_at_9p6"] = float(ber_uncoded(req_unc_cfg))

    e_conv_ub = solve(lambda e: float(ber_conv_union(e)), 2, 8)
    res["conv_union_req_db"] = e_conv_ub
    e_conv_hard = solve(ber_conv_union_hard, 3, 10)
    res["conv_union_hard_req_db"] = e_conv_hard
    res["soft_minus_hard_db"] = e_conv_hard - e_conv_ub

    # Monte Carlo points (conv alone), Eb/N0 per bit into the conv encoder
    rng = np.random.default_rng(20261201)
    mc = []
    for e in [1.5, 1.75, 2.0, 2.25, 2.5, 3.0, 3.5, 4.0]:
        n = 200_000 if e <= 3.0 else (400_000 if e <= 3.5 else 1_000_000)
        ber, byer, per_bad, nerr = conv_monte_carlo(e, n, rng)
        mc.append({"ebn0_db": e, "n_bits": n, "ber": ber, "byte_er": byer,
                   "bits_per_bad_byte": per_bad, "n_err": nerr,
                   "union_bound": float(ber_conv_union(e))})
    res["conv_mc"] = mc

    # concatenated: Eb/N0 per information bit = conv-input Eb/N0 - 10log(255/223)
    rs_pen = 10.0 * math.log10(1.0 / R_RS)
    res["rs_rate_penalty_db"] = rs_pen
    concat = []
    for m in mc:
        ps_out = rs_symbol_error_out(m["byte_er"])
        ber_out = ps_out * m["bits_per_bad_byte"] / 8.0
        concat.append({"ebn0_info_db": m["ebn0_db"] + rs_pen, "byte_er_in": m["byte_er"],
                       "ber_out": ber_out})
    res["concat"] = concat
    # interpolate log BER vs Eb/N0 to find the 1e-5 point
    xs = np.array([c["ebn0_info_db"] for c in concat])
    ys = np.array([math.log10(max(c["ber_out"], 1e-300)) for c in concat])
    ok = ys > -60
    # find the bracket around -5
    e_cat = None
    for i in range(len(xs) - 1):
        if ys[i] >= -5 >= ys[i + 1]:
            e_cat = float(xs[i] + (xs[i + 1] - xs[i]) * (-5 - ys[i]) / (ys[i + 1] - ys[i]))
    res["concat_req_db"] = e_cat

    e_rs = solve(ber_rs_only, 3, 10)
    res["rs_only_req_db"] = e_rs
    # limit check: leading term only
    p = float(qfunc(math.sqrt(2.0 * R_RS * db2lin(e_rs))))
    ps = 1.0 - (1.0 - p) ** 8
    lead = (T_RS + 1) / N_RS * comb(N_RS, T_RS + 1) * ps ** (T_RS + 1) * (1 - ps) ** (N_RS - T_RS - 1) * p / ps
    res["rs_only_leading_term_frac"] = float(lead / ber_rs_only(e_rs))

    res["capacity_r_half_db"] = capacity_limit_db(0.5)
    res["capacity_r_concat_db"] = capacity_limit_db(0.5 * R_RS)
    res["capacity_r_rs_db"] = capacity_limit_db(R_RS)
    res["rate_concat"] = 0.5 * R_RS

    gains = {
        "conv_soft": e_unc - e_conv_ub,
        "concat": e_unc - e_cat if e_cat else None,
        "rs_only": e_unc - e_rs,
    }
    res["gains_db"] = gains
    res["configured"] = {"CONV_RS": tiers["LOW"]["coding_gain_db"],
                         "RS": tiers["HIGH"]["coding_gain_db"],
                         "required_uncoded": req_unc_cfg}
    # effective required Eb/N0 and margin consequence
    res["cfg_required_concat_db"] = req_unc_cfg - tiers["LOW"]["coding_gain_db"]
    res["cfg_required_rs_db"] = req_unc_cfg - tiers["HIGH"]["coding_gain_db"]
    res["margin_shift_high_db"] = e_rs - res["cfg_required_rs_db"]
    res["margin_shift_low_db"] = (e_cat - res["cfg_required_concat_db"]) if e_cat else None
    # HIGH at Troll 5 deg: 26.0 dB (NUMBERS.md N2) -> corrected
    res["high_troll_5deg_corrected_db"] = 26.0 - res["margin_shift_high_db"]

    # curves for the figure
    grid = np.linspace(0, 11, 111)
    res["curve_grid_db"] = grid.tolist()
    res["curve_uncoded"] = [float(ber_uncoded(e)) for e in grid]
    res["curve_conv_union"] = [float(min(ber_conv_union(e), 0.5)) for e in grid]
    res["curve_rs_only"] = [float(ber_rs_only(e)) for e in grid]

    json.dump(res, open(OUT, "w"), indent=1)
    p = lambda k, v, u="": print(f"{k:45s} {v}{u}")
    p("uncoded required Eb/N0 @1e-5", f"{e_unc:.2f}", " dB")
    p("uncoded BER at 9.6 dB", f"{res['uncoded_ber_at_9p6']:.2e}")
    p("conv soft union bound req", f"{e_conv_ub:.2f}", " dB")
    p("conv hard union bound req", f"{e_conv_hard:.2f}", " dB")
    for m in mc:
        p(f"  MC conv {m['ebn0_db']} dB", f"BER {m['ber']:.2e} (UB {m['union_bound']:.2e}), byte ER {m['byte_er']:.2e}, bits/bad byte {m['bits_per_bad_byte']:.2f}, n_err {m['n_err']}")
    for c in concat:
        p(f"  concat {c['ebn0_info_db']:.2f} dB", f"byteER_in {c['byte_er_in']:.2e} BER_out {c['ber_out']:.2e}")
    p("concat required (interp)", f"{e_cat:.2f}", " dB")
    p("RS-only hard required", f"{e_rs:.2f}", " dB")
    p("RS leading-term fraction", f"{res['rs_only_leading_term_frac']:.3f}")
    p("capacity r=1/2", f"{res['capacity_r_half_db']:.2f}", " dB")
    p("capacity r=0.437", f"{res['capacity_r_concat_db']:.2f}", " dB")
    p("capacity r=0.875", f"{res['capacity_r_rs_db']:.2f}", " dB")
    p("gains conv/concat/rs", f"{gains['conv_soft']:.2f} / {gains['concat']:.2f} / {gains['rs_only']:.2f}", " dB")
    p("configured CONV_RS / RS", f"{res['configured']['CONV_RS']} / {res['configured']['RS']}", " dB")
    p("margin shift HIGH / LOW", f"{res['margin_shift_high_db']:.2f} / {res['margin_shift_low_db']:.2f}", " dB")
    p("HIGH Troll 5 deg corrected", f"{res['high_troll_5deg_corrected_db']:.1f}", " dB")


if __name__ == "__main__":
    main()
