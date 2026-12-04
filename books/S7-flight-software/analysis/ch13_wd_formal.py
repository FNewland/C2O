#!/usr/bin/env python3
"""Ch. 13 WE13.2 -- explicit-state model check of the independent watchdog FSM (E-1, E-5).

Model (one step = one prescaled tick). State (cnt, mon):
  cnt : the watchdog counter, w bits (0 .. 2^w - 1);
  mon : the property monitor, ticks since the last kick or reset, saturating at T + 1.
Input per tick: kick in {0, 1}.
Design (two variants of the timeout comparison):
  if kick:                 cnt <- 0, mon <- 0
  elif timeout(cnt):       reset fires; cnt <- 0, mon <- 0
  else:                    cnt <- cnt + 1 (mod 2^w), mon <- min(mon + 1, T + 1)
  timeout(cnt) is  cnt == T  ('eq' variant)  or  cnt >= T  ('ge' variant).
Property P(s): mon <= T  ("reset within T ticks of the last kick").

For each (w, T, variant) the script computes
  * reachability of a P-violation from the reset state (bounded model check by BFS);
  * the smallest k for which k-induction proves P over ALL 2^w (T + 2) states, i.e. one
    more than the longest run of P-states that can end in a violating state;
  * the same with the strengthening invariant cnt == mon added (expected k = 1).
Also prints what the E-5 watchdog (60 s) needs if counted in 20 MHz clock cycles versus a
1 Hz prescaled tick. Writes ch13_wd_formal.json.
"""
from __future__ import annotations

import json
import math
from collections import deque
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent


def make(w, T, variant):
    size = 1 << w

    def timeout(c):
        return c == T if variant == "eq" else c >= T

    def step(s, kick):
        c, m = s
        if kick or timeout(c):
            return (0, 0)
        return ((c + 1) % size, min(m + 1, T + 1))

    states = [(c, m) for c in range(size) for m in range(T + 2)]
    return states, step


def bmc_reachable_violation(w, T, variant):
    states, step = make(w, T, variant)
    seen = {(0, 0)}
    q = deque([(0, 0)])
    while q:
        s = q.popleft()
        if s[1] > T:
            return True
        for k in (0, 1):
            n = step(s, k)
            if n not in seen:
                seen.add(n)
                q.append(n)
    return False


def min_k_induction(w, T, variant, invariant=False):
    states, step = make(w, T, variant)

    def P(s):
        ok = s[1] <= T
        if invariant:
            ok = ok and s[0] == s[1]
        return ok

    succ = {s: {step(s, 0), step(s, 1)} for s in states}
    # B: P-states from which a run of P-states can step into a non-P state
    good = [s for s in states if P(s)]
    B = {s for s in good if any(not P(n) for n in succ[s])}
    changed = True
    while changed:
        changed = False
        for s in good:
            if s not in B and any(n in B for n in succ[s]):
                B.add(s)
                changed = True
    if not B:
        return 1
    # longest path (in states) inside B ending at a state with a non-P successor;
    # Kahn's algorithm on the subgraph detects a cycle (unbounded depth)
    indeg = {s: 0 for s in B}
    for s in B:
        for n in succ[s]:
            if n in B:
                indeg[n] += 1
    order, q = [], deque(s for s in B if indeg[s] == 0)
    while q:
        s = q.popleft()
        order.append(s)
        for n in succ[s]:
            if n in B:
                indeg[n] -= 1
                if indeg[n] == 0:
                    q.append(n)
    if len(order) < len(B):
        return None          # cycle: plain k-induction never closes
    L = {}
    for s in reversed(order):
        best = 1 if any(not P(n) for n in succ[s]) else 0
        for n in succ[s]:
            if n in B and L.get(n, 0):
                best = max(best, L[n] + 1)
        L[s] = best
    lmax = max(L.values())
    return lmax + 1


def main():
    rows = []
    for w in (4, 5, 6, 7, 8):
        T = (1 << w) - 4            # timeout a few counts below the counter's top value
        for variant in ("eq", "ge"):
            rows.append({
                "w": w, "T": T, "variant": variant, "states": (1 << w) * (T + 2),
                "violation_reachable": bmc_reachable_violation(w, T, variant),
                "k_induction_plain": min_k_induction(w, T, variant),
                "k_induction_with_invariant": min_k_induction(w, T, variant, invariant=True),
            })
    e5_timeout_s = 60.0
    f_clk = 20e6
    cycles = e5_timeout_s * f_clk
    out = {
        "rows": rows,
        "limiting_case_T1_w3": {"ge": min_k_induction(3, 1, "ge"), "eq": min_k_induction(3, 1, "eq")},
        "E5_watchdog": {
            "timeout_s": e5_timeout_s,
            "clock_Hz": f_clk,
            "cycles": cycles,
            "counter_bits_in_clock_cycles": math.ceil(math.log2(cycles + 1)),
            "counter_bits_at_1Hz_tick": math.ceil(math.log2(e5_timeout_s + 1)),
            "prescaler_bits_20MHz_to_1Hz": math.ceil(math.log2(f_clk)),
            "plain_induction_depth_clock_cycles": cycles + 1,
            "plain_induction_depth_1Hz": e5_timeout_s + 1,
        },
    }
    (HERE / "ch13_wd_formal.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
