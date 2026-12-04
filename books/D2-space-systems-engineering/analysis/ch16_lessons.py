#!/usr/bin/env python3
"""D2 Chapter 16: lessons from documented failures -- the chapter's numbers and checks.

16A  Cause -> process matrix for the six cases of the chapter (typed from the reports as cited
     in the chapter; one row per cause, one column per SE process). Counts per process and per
     case.
16B  The unit factor at the heart of the Mars Climate Orbiter loss (1 lbf s = 4.448222 N s),
     and the relative cost of finding a requirements error late (STECKLEIN-2004 ranges).
16C  Two checks run on the EOSAT-1 configuration as lessons turned into rules:
     (i)  MCO rule: every numeric leaf key in sim/configs/eosat1/subsystems/*.yaml carries a
          unit in its name, or is dimensionless by name (counts, ids, flags, ratios), or is
          listed; the script reports the share of numeric keys whose unit cannot be read from
          the key name.
     (ii) Hitomi rule: every telecommand that writes on-board memory or parameters carries a
          criticality class in commands/tc_catalog.yaml; the script lists those that do not.

Usage:  python3 ch16_lessons.py [--json out.json]
"""
import argparse
import datetime as dt
import json
import pathlib
import re
from collections import Counter

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"

PROCESSES = ["Interfaces", "Verification", "Reviews", "Margins", "Config. mgmt", "Risk and culture", "Ops change"]
# case, cause (paraphrased from the cited report), cause class, processes that should have caught it
CAUSES = [
    ("MCO", "Ground software produced thruster impulse in lbf s; the interface specification required N s", "direct", ["Interfaces", "Verification"]),
    ("MCO", "No end-to-end verification of the ground trajectory software against the interface", "contributing", ["Verification"]),
    ("MCO", "Trajectory discrepancies seen in cruise were handled informally, not escalated", "contributing", ["Risk and culture", "Reviews"]),
    ("MPIAT", "Fixed cost, schedule and launch left margins as the only variable; missions under-funded", "organisational", ["Margins", "Risk and culture"]),
    ("MPIAT", "Reserves and margins eroded without the risk being made visible to decision makers", "organisational", ["Margins", "Reviews"]),
    ("Genesis", "G-switch sensors installed inverted, following a design drawing error", "direct", ["Interfaces", "Verification"]),
    ("Genesis", "Planned centrifuge test replaced by a drawing comparison with a heritage design", "contributing", ["Verification", "Config. mgmt"]),
    ("Genesis", "Design reviews did not reach the depth needed to find the inversion", "contributing", ["Reviews"]),
    ("Columbia", "Foam strike damage to the wing leading edge (physical cause)", "direct", ["Margins"]),
    ("Columbia", "Repeated foam shedding accepted as normal on the strength of past success", "organisational", ["Risk and culture", "Reviews"]),
    ("Columbia", "Schedule pressure and weak independence of safety and engineering voices", "organisational", ["Risk and culture"]),
    ("Hitomi", "Thruster control parameters uploaded after a configuration change were wrong and not checked on a simulator", "direct", ["Ops change", "Config. mgmt", "Verification"]),
    ("Hitomi", "Attitude estimate error not caught; safe-mode response made the spin worse", "contributing", ["Verification", "Ops change"]),
    ("Hitomi", "Unplanned operational change without clear process ownership", "organisational", ["Ops change", "Risk and culture"]),
]

UNIT_SUFFIX = re.compile(
    r"(_(s|ms|us|min|h|hz|khz|mhz|ghz|w|mw|kw|v|mv|a|ma|ah|wh|j|kg|g|m|mm|cm|cm3|km|m2|m3|n|nm|mnm|nms|"
    r"bar|pa|kpa|c|k|degc|deg|rad|rads|dps|degs|db|dbw|dbm|dbi|dbk|bps|kbps|mbps|pct|percent|ppm|"
    r"um|nm2|urad|mrad|kgm2|am2|wm2|ohm|f|bits|bytes|kb|mb|days|years|yr|orbits|ticks|m_s|km_s|n_s|"
    r"lux|sec|arcsec|rtsec|dps_rtsec|kgm3|hours|seconds|bytes_per_s|kg_m3|w_m2|w_k|j_k|deg_s|rpm|g0|grms|v_per_cell)(?=_|$))"
    r"|(^|_)(t|tau)_?\w*_(s|ms)$",
    re.IGNORECASE)
DIMENSIONLESS = re.compile(
    r"(count|number|num|n_|_n$|^n$|id$|_id|index|idx|version|enabled|enable|flag|mode|state|factor|ratio|"
    r"fraction|frac|gain|coeff|coef|efficiency|eff$|albedo|emissivity|absorptivity|alpha|epsilon|"
    r"cd$|c_d|order|priority|level|bit|mask|sid|apid|service|subtype|func|channel|pixels|bands|"
    r"lines|cells|strings|parallel|series|redundan|sigma|weight|scale|threshold_pct|seed|code|"
    r"cycles|tiers|rung|width|depth|bands|max_events|hysteresis|zeta|^cr$|degradation|substeps)", re.IGNORECASE)


def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, f"{path}.{k}" if path else str(k))
    elif isinstance(node, list):
        if node and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in node):
            yield path, node
        else:
            for i, v in enumerate(node):
                yield from walk(v, f"{path}[{i}]")
    else:
        if isinstance(node, (int, float)) and not isinstance(node, bool):
            yield path, node


def unit_audit():
    rows = []
    for f in sorted((CFG / "subsystems").glob("*.yaml")):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        for path, val in walk(d):
            leaf = re.sub(r"\[\d+\]", "", path.split(".")[-1])
            if re.fullmatch(r"\d+", leaf) or leaf == "":
                leaf = re.sub(r"\[\d+\]", "", path.split(".")[-2]) if "." in path else leaf
            if "param_ids" in path or leaf.startswith("0x") or f.name == "memory_map.yaml":
                cls = "id"
            elif UNIT_SUFFIX.search(leaf):
                cls = "unit"
            elif DIMENSIONLESS.search(leaf):
                cls = "dimensionless"
            else:
                cls = "unknown"
            rows.append((f.name, path, cls))
    c = Counter(r[2] for r in rows)
    per_file = {}
    for fn in sorted({r[0] for r in rows}):
        cc = Counter(r[2] for r in rows if r[0] == fn)
        per_file[fn] = dict(cc)
    numeric_nonid = c["unit"] + c["dimensionless"] + c["unknown"]
    return {"counts": dict(c), "numeric_nonid": numeric_nonid,
            "unknown_pct": 100 * c["unknown"] / numeric_nonid, "unit_pct": 100 * c["unit"] / numeric_nonid,
            "per_file": per_file, "examples_unknown": [r[1] for r in rows if r[2] == "unknown"][:25]}


def tc_audit():
    cmds = yaml.safe_load(open(CFG / "commands" / "tc_catalog.yaml", encoding="utf-8"))["commands"]
    crit = Counter(str(c.get("criticality")) for c in cmds)
    writers = [c for c in cmds if c["service"] in (6, 20) and c["subtype"] in (2, 3)
               or c["name"].startswith("OBCP_LOAD") or "SET_TORQUE_GAIN" in c["name"]]
    unclassified = [c["name"] for c in writers if not c.get("criticality")]
    return {"n_commands": len(cmds), "criticality": dict(crit),
            "writers": [c["name"] for c in writers], "writers_unclassified": unclassified}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(HERE / "ch16_results.json"))
    a = ap.parse_args()
    per_proc = Counter(p for c in CAUSES for p in c[3])
    per_case = Counter(c[0] for c in CAUSES)
    per_class = Counter(c[2] for c in CAUSES)
    lbf_s = 4.4482216152605
    stecklein = {"design": (3, 8), "build": (7, 16), "integration_test": (21, 78), "operations": (29, 1500)}
    ua, ta = unit_audit(), tc_audit()
    p7 = {"should_Ns": 12.5 * lbf_s, "low_pct": 100 * (1 - 1 / lbf_s), "high_factor": lbf_s}
    total_numeric = sum(ua["counts"].values())
    print("Problems P16.7", p7, "total numeric leaves", total_numeric)
    print("16A causes", len(CAUSES), "per case", dict(per_case), "per class", dict(per_class))
    print("    per process", {p: per_proc[p] for p in PROCESSES})
    print(f"16B 1 lbf s = {lbf_s:.6f} N s; impulse reported in lbf s read as N s is low by a factor {lbf_s:.2f} "
          f"({100*(1-1/lbf_s):.1f} % of the true impulse missing)")
    print("    STECKLEIN ranges", stecklein)
    print("16C unit audit", ua["counts"], f"numeric non-id {ua['numeric_nonid']}, unit in name {ua['unit_pct']:.1f} %, unknown {ua['unknown_pct']:.1f} %")
    for fn, v in ua["per_file"].items():
        print("     ", fn, v)
    print("     examples unknown:", ua["examples_unknown"])
    print("    TC audit", ta["n_commands"], ta["criticality"], "writers", ta["writers"], "unclassified", ta["writers_unclassified"])
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump({"date": dt.date.today().isoformat(), "causes": CAUSES, "processes": PROCESSES,
                   "per_process": dict(per_proc), "per_case": dict(per_case), "per_class": dict(per_class),
                   "lbf_s": lbf_s, "stecklein": stecklein, "unit_audit": ua, "tc_audit": ta}, f, indent=1)


if __name__ == "__main__":
    main()
