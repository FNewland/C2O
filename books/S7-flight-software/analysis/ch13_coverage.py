#!/usr/bin/env python3
"""Ch. 13 section 13.3 -- functional coverage closure of the BCH decoder test (Fig. 13.2).

Coverage model (129 bins):
  * 126 single-error bins: error position 0..62 crossed with the direction of the flip
    (a transmitted 0 received as 1, or a 1 received as 0);
  * 1 clean bin, 1 double-error bin, 1 filler-bit-flip bin.
Constrained-random stimulus: P(clean) = 0.25, P(single) = 0.50, P(double) = 0.20,
P(filler flip) = 0.05; single-error position uniform, data random.

Outputs: closure curves from 5 seeds (ch13_bch_golden.ccsds_decode checks every test),
the analytic expectation E[covered](n) = sum_b 1 - (1 - p_b)^n, the number of tests to
reach 95 % and 100 %, and the coupon-collector check. Writes ch13_coverage.json.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np

from ch13_bch_golden import ccsds_decode, ccsds_encode, flip

HERE = Path(__file__).resolve().parent
P_CLEAN, P_SINGLE, P_DOUBLE, P_FILLER = 0.25, 0.50, 0.20, 0.05
N_TESTS = 4000
SEEDS = [1, 2, 3, 4, 5]


def bin_probs():
    p = [P_SINGLE / 126.0] * 126 + [P_CLEAN, P_DOUBLE, P_FILLER]
    return np.array(p)


def run(seed):
    rng = random.Random(seed)
    covered = set()
    curve = []
    failures = 0
    for _ in range(N_TESTS):
        d = bytes(rng.getrandbits(8) for _ in range(7))
        blk = ccsds_encode(d)
        u = rng.random()
        if u < P_CLEAN:
            out, st = ccsds_decode(blk)
            ok = st == "clean" and out == d
            b = 126
        elif u < P_CLEAN + P_SINGLE:
            pos = rng.randrange(63)
            bit = (blk[pos // 8] >> (7 - pos % 8)) & 1
            out, st = ccsds_decode(flip(blk, pos))
            ok = st == "corrected" and out == d
            b = 2 * pos + bit
        elif u < P_CLEAN + P_SINGLE + P_DOUBLE:
            p, q = rng.sample(range(63), 2)
            out, st = ccsds_decode(flip(flip(blk, p), q))
            ok = st == "detected"
            b = 127
        else:
            out, st = ccsds_decode(flip(blk, 63))
            ok = st == "clean" and out == d
            b = 128
        failures += (not ok)
        covered.add(b)
        curve.append(len(covered))
    return curve, failures


def main():
    p = bin_probs()
    n = np.arange(1, N_TESTS + 1)
    expected = np.array([np.sum(1 - (1 - p) ** k) for k in n])
    curves, fails = zip(*(run(s) for s in SEEDS))
    first_full = [next((i + 1 for i, c in enumerate(cv) if c == 129), None) for cv in curves]
    n95 = int(n[np.argmax(expected >= 0.95 * 129)])
    # analytic expectation of tests to full coverage (all bins), by integration of
    # P(T > n) = 1 - prod_b (1 - (1-p_b)^n)
    k = np.arange(0, 40000)
    surv = 1 - np.prod(1 - np.power.outer(1 - p, k).T, axis=1)
    e_full = float(np.sum(surv))
    # coupon-collector check for the 126 equiprobable single-error bins alone
    h126 = sum(1.0 / i for i in range(1, 127))
    e_single_only = 126 * h126 / P_SINGLE
    out = {
        "bins": 129,
        "tests_per_seed": N_TESTS,
        "failures_all_seeds": int(sum(fails)),
        "tests_to_100pct_by_seed": first_full,
        "expected_tests_to_95pct": n95,
        "expected_tests_to_100pct": round(e_full, 0),
        "coupon_collector_single_bins_only": round(e_single_only, 0),
        "directed_tests_to_close": 129,
        "curves": {str(s): c[::10] for s, c in zip(SEEDS, curves)},
        "expected_curve": [round(float(x), 2) for x in expected[::10]],
        "curve_step": 10,
    }
    (HERE / "ch13_coverage.json").write_text(json.dumps(out))
    short = {k: v for k, v in out.items() if k not in ("curves", "expected_curve")}
    print(json.dumps(short, indent=2))


if __name__ == "__main__":
    main()
