#!/usr/bin/env python3
"""S7 Chapter 3 -- priority inversion and its cure (worked example 3.3).

A three-task set in the pattern of the Mars Pathfinder account (PATHFINDER):
a high-priority bus task H and a low-priority data task L share a mutex; a
medium-priority communications task M needs no mutex.  The timings are
illustrative [ASSUMPTION], chosen so the effect is visible; the Pathfinder
account gives no task timings.

Simulated in 0.1 ms steps under three protocols: no protocol, priority
inheritance (PIP) and the immediate priority ceiling protocol (IPCP).
Independent check: the blocking bound of PIP/IPCP for H is the longest
critical section of a lower-priority task (here L's), so H's response must
equal C_H + CS_L remaining, and M must not delay H at all.
Writes ch03_inversion.json (timelines for figure 3.3).
"""
from __future__ import annotations
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
DT = 0.1  # ms

# name, priority (higher = more urgent), release (ms), segments [(kind, ms)]
TASKS = [
    {"n": "H", "p": 3, "r": 2.0, "seg": [("cpu", 1.0), ("cs", 2.0), ("cpu", 1.0)], "D": 10.0},
    {"n": "M", "p": 2, "r": 3.0, "seg": [("cpu", 25.0)], "D": None},
    {"n": "L", "p": 1, "r": 0.0, "seg": [("cpu", 1.0), ("cs", 6.0), ("cpu", 2.0)], "D": None},
]
CEIL = 3  # ceiling of the mutex = highest priority of its users (H)

def run(protocol):
    st = [{"i": 0, "left": round(t["seg"][0][1] / DT), "done": None, "in_cs": False} for t in TASKS]
    owner = None; tl = []; t = 0
    while any(s["done"] is None for s in st) and t < 1000:
        now = t * DT
        ready = []
        for k, (tk, s) in enumerate(zip(TASKS, st)):
            if s["done"] is not None or now + 1e-9 < tk["r"]:
                continue
            kind = tk["seg"][s["i"]][0]
            if kind == "cs" and not s["in_cs"] and owner not in (None, k):
                continue  # blocked on the mutex
            ready.append(k)
        def prio(k):
            p = TASKS[k]["p"]
            if owner == k and st[k]["in_cs"]:
                if protocol == "PIP":
                    waiting = [TASKS[j]["p"] for j in range(len(TASKS)) if j != k and st[j]["done"] is None
                               and now + 1e-9 >= TASKS[j]["r"] and TASKS[j]["seg"][st[j]["i"]][0] == "cs"
                               and not st[j]["in_cs"]]
                    p = max([p] + waiting)
                elif protocol == "IPCP":
                    p = max(p, CEIL)
            return p
        k = max(ready, key=prio) if ready else None
        tl.append(None if k is None else TASKS[k]["n"] + ("*" if k is not None and st[k]["in_cs"] or
                  (k is not None and TASKS[k]["seg"][st[k]["i"]][0] == "cs") else ""))
        if k is not None:
            s = st[k]
            if TASKS[k]["seg"][s["i"]][0] == "cs" and not s["in_cs"]:
                s["in_cs"] = True; owner = k
            s["left"] -= 1
            if s["left"] == 0:
                if s["in_cs"]:
                    s["in_cs"] = False; owner = None
                s["i"] += 1
                if s["i"] == len(TASKS[k]["seg"]):
                    s["done"] = round((t + 1) * DT, 1)
                else:
                    s["left"] = round(TASKS[k]["seg"][s["i"]][1] / DT)
        t += 1
    resp = {TASKS[k]["n"]: round(st[k]["done"] - TASKS[k]["r"], 1) for k in range(len(TASKS))}
    return resp, tl

out = {"tasks": TASKS, "dt_ms": DT}
for proto in ("none", "PIP", "IPCP"):
    r, tl = run(proto)
    out[proto] = {"response_ms": r, "H_meets_deadline": r["H"] <= TASKS[0]["D"], "timeline": tl}
    print(proto, r, "H meets 10 ms deadline:", r["H"] <= TASKS[0]["D"])
# independent check: L enters its CS at 1.0 ms, H released at 2.0 ms -> L has 5.0 ms of CS left.
# With PIP or IPCP, H is blocked at most once, for the rest of L's critical
# section: R_H = C_H + B_H = 4.0 + 5.0 = 9.0 ms, whatever M does.
CS_left = 6.0 - (TASKS[0]["r"] - 1.0)
expect = sum(d for _, d in TASKS[0]["seg"]) + CS_left
out["check_expected_H_PIP_ms"] = expect
out["check_pass"] = out["PIP"]["response_ms"]["H"] == expect and out["IPCP"]["response_ms"]["H"] == expect
print("check expected H with PIP", expect, out["check_pass"])
# problem 3.8: M runs 50 ms
TASKS[1]["seg"] = [("cpu", 50.0)]
out["P3_8"] = {p: run(p)[0]["H"] for p in ("none", "PIP")}
TASKS[1]["seg"] = [("cpu", 25.0)]
print("P3_8", out["P3_8"])
(HERE / "ch03_inversion.json").write_text(json.dumps(out))
