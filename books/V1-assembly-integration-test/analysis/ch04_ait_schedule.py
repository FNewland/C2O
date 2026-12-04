#!/usr/bin/env python3
"""V1 Chapter 4 -- EOSAT-1 integration tree and AIT campaign schedule (CPM).

    python3 books/V1-assembly-integration-test/analysis/ch04_ait_schedule.py

`tools/aitplan/` (TOOLS.md B3) is not built; this is its prototype. Durations
are planning assumptions in working days, stated in Chapter 4 Table 4.6;
the TVAC duration comes from the chamber time of Chapter 10 (ch10_tvac.json:
144 h continuous = 6.0 days, four 22.0 h cycles plus pump-down, bake, set-up and
balance) plus break-down, taken as 7 working days of continuous operation.

Method: forward pass (early start/finish), backward pass (late start/finish),
total float = LS - ES. Checks: (1) the critical activities have zero total
float and form a connected chain from start to finish; (2) the project
duration equals the longest path found by exhaustive path enumeration (an
independent route); (3) a two-week TVAC slip moves the end by the slip less
the float of the TVAC chain (zero here).
"""
from __future__ import annotations

import math

# id, name, duration (working days), predecessors, resource/facility
ACTS = [
    ("A01", "Receive units, incoming inspection", 5, [], "cleanroom"),
    ("A02", "FlatSat integration, EGSE validation", 15, [], "lab"),
    ("A03", "Flight software load, procedure validation on FlatSat and simulator", 10, ["A02"], "lab"),
    ("A04", "Structure and harness assembly, harness checks", 5, ["A01"], "cleanroom"),
    ("A05", "Power core: battery, EPS/PDU, OBC; safe-to-mate", 4, ["A04"], "cleanroom"),
    ("A06", "Avionics and RF: radios, AOCS units", 6, ["A05", "A03"], "cleanroom"),
    ("A07", "Payload and propulsion module", 5, ["A06"], "cleanroom"),
    ("A08", "Closure, wings stowed, initial CPT", 5, ["A07"], "cleanroom"),
    ("A09", "Initial deployment tests and re-stow", 3, ["A08"], "cleanroom"),
    ("A10", "Mass properties and magnetic dipole", 3, ["A09"], "cleanroom"),
    ("A11", "Transport to vibration facility", 2, ["A10"], "transport"),
    ("A12", "Random vibration, signature sweeps, 3 axes", 5, ["A11"], "shaker"),
    ("A13", "Post-vibration inspection and reduced functional test", 3, ["A12"], "cleanroom"),
    ("A14", "Transport to TVAC facility", 2, ["A13"], "transport"),
    ("A15", "Bake-out, thermal balance, 4 TVAC cycles", 7, ["A14"], "TVAC"),
    ("A16", "Post-TVAC CPT", 3, ["A15"], "cleanroom"),
    ("A17", "RF self-compatibility and RF compatibility", 4, ["A16"], "RF room"),
    ("A18", "Final deployment test, burn-wire refurbishment", 3, ["A16"], "cleanroom"),
    ("A19", "System validation test with the operations team", 5, ["A17", "A03"], "cleanroom"),
    ("A20", "Final CPT, inhibit check, final mass", 3, ["A18", "A19"], "cleanroom"),
    ("A21", "Pre-shipment review, packing", 4, ["A20"], "cleanroom"),
]

INTEGRATION_TREE = {
    "S0 Structure and harness": ["6U frame, rails, decks", "Harness (checked on the bench)"],
    "S1 Power core": ["Battery pack (BPX)", "EPS/PDU electronics", "OBC pair"],
    "S2 Avionics and RF": ["S-band transceiver and patches", "UHF beacon and dipole",
                           "Reaction wheels (4)", "Magnetorquers (3)", "Star trackers (2)",
                           "Gyros, magnetometer, Sun sensors", "GPS receiver"],
    "S3 Payload and propulsion": ["Imager and FPA cooler", "Propulsion module (dry)"],
    "S4 Closure": ["Body panels (6)", "Solar wings (2), stowed", "RBF pin, switches"],
}

WEEK = 5


def cpm(acts):
    d = {a[0]: a[2] for a in acts}
    pred = {a[0]: a[3] for a in acts}
    order = [a[0] for a in acts]           # listed in topological order
    es, ef = {}, {}
    for i in order:
        es[i] = max((ef[p] for p in pred[i]), default=0)
        ef[i] = es[i] + d[i]
    T = max(ef.values())
    succ = {i: [j for j in order if i in pred[j]] for i in order}
    lf, ls = {}, {}
    for i in reversed(order):
        lf[i] = min((ls[s] for s in succ[i]), default=T)
        ls[i] = lf[i] - d[i]
    tf = {i: ls[i] - es[i] for i in order}
    return T, es, ef, ls, lf, tf, succ


def longest_path_enum(acts):
    d = {a[0]: a[2] for a in acts}
    pred = {a[0]: a[3] for a in acts}
    succ = {i: [j for j in d if i in pred[j]] for i in d}
    starts = [i for i in d if not pred[i]]
    best = (0, None)

    def walk(i, length, path):
        nonlocal best
        length += d[i]; path = path + [i]
        if not succ[i]:
            if length > best[0]:
                best = (length, path)
            return
        for s in succ[i]:
            walk(s, length, path)
    for s in starts:
        walk(s, 0, [])
    return best


def main():
    T, es, ef, ls, lf, tf, succ = cpm(ACTS)
    print(f"activities {len(ACTS)}; duration {T} working days = {T/WEEK:.1f} weeks")
    crit = [a[0] for a in ACTS if tf[a[0]] == 0]
    print("critical:", " ".join(crit))
    for a in ACTS:
        i = a[0]
        print(f"  {i} ES {es[i]:3d} EF {ef[i]:3d} LS {ls[i]:3d} LF {lf[i]:3d} TF {tf[i]:3d}  {a[1]}")
    L, path = longest_path_enum(ACTS)
    print(f"check: enumerated longest path {L} d: {' '.join(path)}")
    assert L == T and set(path) <= set(crit)
    # facility days
    fac = {}
    for a in ACTS:
        fac[a[4]] = fac.get(a[4], 0) + a[2]
    print("facility working days:", fac)
    env = sum(a[2] for a in ACTS if a[0] in ("A11", "A12", "A13", "A14", "A15", "A16"))
    print(f"environmental block A11-A16: {env} d = {env/T*100:.0f} % of campaign")
    integ = sum(a[2] for a in ACTS if a[0] in ("A04", "A05", "A06", "A07", "A08"))
    print(f"integration block A04-A08: {integ} d")
    # margin policy
    for pct in (20, 25):
        print(f"  schedule margin {pct} %: {math.ceil(T*pct/100)} d -> {T+math.ceil(T*pct/100)} d"
              f" = {(T+math.ceil(T*pct/100))/WEEK:.1f} weeks")
    # TVAC slip 2 weeks
    acts2 = [(a[0], a[1], a[2], list(a[3]) + (["SLIP"] if a[0] == "A15" else []), a[4]) for a in ACTS]
    acts2.insert(0, ("SLIP", "TVAC chamber not available", es["A15"] + 10, [], "TVAC"))
    T2, es2, *_ , tf2, _ = cpm(acts2)
    print(f"TVAC slips 10 d: duration {T2} d (+{T2-T}); TVAC starts day {es2['A15']} instead of {es['A15']}")
    # recovery: swap order (TVAC before vibration not allowed per Ch.4 rationale);
    # move RF self-compat and SVT before TVAC? show alternative: run A17 and A19 while waiting
    alt = []
    for a in ACTS:
        if a[0] == "A17":
            alt.append(("A17", a[1], a[2], ["A13"], a[4]))
        elif a[0] == "A14":
            alt.append(("A14", a[1], a[2], ["A13", "A17", "A19x"], a[4]))
        elif a[0] == "A19":
            alt.append(("A19", a[1], 2, ["A16"], a[4]))       # short SVT re-run after TVAC
        else:
            alt.append(a)
    alt.insert(alt.index(next(x for x in alt if x[0] == "A14")),
               ("A19x", "SVT main run during the wait", 5, ["A17", "A03"], "cleanroom"))
    alt = [(a[0], a[1], a[2], list(a[3]) + (["SLIP"] if a[0] == "A15" else []), a[4]) for a in alt]
    # rebuild topological order: SLIP first, then as listed
    alt.insert(0, ("SLIP", "TVAC chamber not available", es["A15"] + 10, [], "TVAC"))
    order_ok = []
    remaining = alt[:]
    while remaining:
        for a in remaining:
            if all(p in [o[0] for o in order_ok] for p in a[3]):
                order_ok.append(a); remaining.remove(a); break
    T3, es3, *_ = cpm(order_ok)
    print(f"recovery (RF tests and SVT moved into the wait, short SVT after TVAC): duration {T3} d (+{T3-T})")
    # TVAC staffing: chamber time from Chapter 10 (ch10_tvac.json), 8 h shifts, 2 people per shift minimum
    import json
    from pathlib import Path
    tv = json.loads((Path(__file__).resolve().parent / "ch10_tvac.json").read_text(encoding="utf-8"))
    camp, cyc = tv["T.campaign_4cyc_h"]["value"], tv["T.cycle_h"]["value"]
    shifts = math.ceil(camp / 8)
    print(f"TVAC continuous {camp:.1f} h -> {shifts} eight-hour shifts; at 2 people/shift {2*shifts} person-shifts;"
          f" a 6-person team works {2*shifts/6:.1f} shifts each")
    # Problem 4.7: A02 = 10 d
    acts7 = [(a[0], a[1], 10 if a[0] == "A02" else a[2], a[3], a[4]) for a in ACTS]
    T7, es7, ef7, ls7, lf7, tf7, _ = cpm(acts7)
    print(f"P4.7 A02=10 d: duration {T7} d, TF(A05) = {tf7['A05']} d")
    # Problem 4.8: six cycles
    t6 = 6 * cyc + 24 + 8 + 24
    print(f"P4.8 six cycles: {t6:.1f} h -> {math.ceil(t6/8)} shifts, {2*math.ceil(t6/8)} person-shifts")
    # cost problem 4.6 [ASSUMPTION: CAD day rates]
    rate = {"shaker": 6000, "TVAC": 8000, "RF room": 3000}
    ext = 5 * rate["shaker"] + 7 * rate["TVAC"] + 4 * rate["RF room"]
    team = 4 * 14 * 900      # 4 people x 14 days x 900 CAD/day travel and subsistence
    print(f"P4.6 external campaign: facilities {ext} CAD + team travel {team} CAD = {ext+team} CAD")


if __name__ == "__main__":
    main()
