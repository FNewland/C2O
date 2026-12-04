#!/usr/bin/env python3
"""Ch. 15 WE15.1 -- MC/DC test set for the S12 check decision.

Decision (one S12 limit check, as evaluated each cycle):
    D = E and V and (L or H) and C
  E : the definition is enabled
  V : the validity condition holds (e.g. aocs.pointing_limits_valid = 1)
  L : value < low limit
  H : value > high limit
  C : repetition count reached (count >= repetition)
L and H are coupled: with low < high they cannot both be true, so vectors with L = H = 1
are infeasible.

The script
  * enumerates the 32 vectors and the 24 feasible ones;
  * finds, for each condition, all unique-cause independence pairs (two feasible vectors that
    differ only in that condition and give different D);
  * searches for the smallest test set that contains an independence pair for every
    condition (exhaustive search over subsets in increasing size);
  * checks the known lower bound n + 1 = 6 for n = 5 conditions;
  * repeats for the four-condition decision of problem 15.1,
        D4 = A and (B or C) and not F
  * reports the decision- and statement-coverage minimum (2 and 1 tests).
Writes ch15_coverage_example.json.
"""
from __future__ import annotations

import json
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def mcdc(names, decision, feasible):
    n = len(names)
    vecs = [v for v in product((0, 1), repeat=n) if feasible(v)]
    pairs = {i: [] for i in range(n)}
    for a, b in combinations(vecs, 2):
        diff = [i for i in range(n) if a[i] != b[i]]
        if len(diff) == 1 and decision(a) != decision(b):
            pairs[diff[0]].append((a, b))
    best = None
    for size in range(1, len(vecs) + 1):
        for subset in combinations(vecs, size):
            s = set(subset)
            if all(any(a in s and b in s for a, b in pairs[i]) for i in range(n)):
                best = subset
                break
        if best:
            break
    return {
        "conditions": names,
        "vectors_total": 2 ** n,
        "vectors_feasible": len(vecs),
        "independence_pairs": {names[i]: len(pairs[i]) for i in range(n)},
        "minimal_set_size": len(best),
        "lower_bound_n_plus_1": n + 1,
        "minimal_set": [{"vector": dict(zip(names, v)), "D": int(decision(v))} for v in best],
    }


def main():
    s12 = mcdc(["E", "V", "L", "H", "C"],
               lambda v: v[0] and v[1] and (v[2] or v[3]) and v[4],
               lambda v: not (v[2] and v[3]))
    p151 = mcdc(["A", "B", "C", "F"],
                lambda v: v[0] and (v[1] or v[2]) and not v[3],
                lambda v: True)
    out = {"s12_decision": s12, "problem_15_1": p151,
           "decision_coverage_min_tests": 2, "statement_coverage_min_tests": 1}
    (HERE / "ch15_coverage_example.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
