#!/usr/bin/env python3
"""D4 Chapter 14 -- software product assurance checks on EOSAT-1's on-board configuration data.

1. FDIR threshold table (subsystems/fdir.yaml): every rule has parameter/condition/threshold/
   level/action; the number in `condition` equals `threshold`; every threshold_ref resolves in
   simulation.yaml and equals its readable copy; counts of gated (min_phase), persistent and
   on_clear rules; the minimum number of test cases for decision coverage of the table logic.
2. S19 event-action table (monitoring/s19_rules.yaml): rule count, enabled count, trigger kinds,
   and the correction history recorded in the file header and in the content test
   (sim/tests/test_content/test_s19_rules_content.py), as a nonconformance metric.
3. OBCPs (obcp/*.yaml): steps, irreversible or protective actions, proposed category.
4. Probability that a random corruption escapes a CRC-16 check, for the upload chain.
Run:  python3 analysis/ch14_sw_audit.py [--json]
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[3]
CFG = ROOT / "sim" / "configs" / "eosat1"
fdir = yaml.safe_load((CFG / "subsystems" / "fdir.yaml").read_text(encoding="utf-8"))
simc = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))
s19 = yaml.safe_load((CFG / "monitoring" / "s19_rules.yaml").read_text(encoding="utf-8"))["s19_rules"]
s12 = yaml.safe_load((CFG / "monitoring" / "s12_definitions.yaml").read_text(encoding="utf-8"))["s12_definitions"]

def resolve(ref: str):
    node = simc
    for k in ref.split("."):
        node = node[k]
    return float(node)

# ---- 1. FDIR table
rules = fdir["rules"]
problems, refs = [], []
for i, r in enumerate(rules):
    for k in ("parameter", "condition", "threshold", "level", "action"):
        if k not in r:
            problems.append(f"rule {i} missing {k}")
    m = re.search(r"[-+]?\d+(\.\d+)?", str(r["condition"]))
    if m and abs(float(m.group()) - float(r["threshold"])) > 1e-9:
        problems.append(f"rule {i} condition {r['condition']} != threshold {r['threshold']}")
    if "threshold_ref" in r:
        v = resolve(r["threshold_ref"])
        refs.append((r["threshold_ref"], v, float(r["threshold"]), abs(v - float(r["threshold"])) < 1e-9))
n_rules = len(rules)
n_gated = sum(1 for r in rules if "min_phase" in r)
n_persist = sum(1 for r in rules if "persist_s" in r)
n_onclear = sum(1 for r in rules if "on_clear" in r)
levels = {lv: sum(1 for r in rules if r["level"] == lv) for lv in sorted({r["level"] for r in rules})}
actions = sorted({r["action"] for r in rules})
# decision-coverage test cases for the table logic: each rule fires / does not fire (2);
# each persistence timer expires / is cleared before expiry (+2); each phase gate below /
# at-or-above min_phase (+2); each on_clear path taken (+1)
tc_min = 2 * n_rules + 2 * n_persist + 2 * n_gated + n_onclear

# ---- 2. S19 table
n_s19 = len(s19)
n_s19_en = sum(1 for r in s19 if r.get("enabled", True))
kinds = {k: sum(1 for r in s19 if r["trigger"]["kind"] == k) for k in ("event", "param")}
# correction history, transcribed from the s19_rules.yaml header comments
corrected = {
    "2026-10-30": [3001, 3002, 3003, 4002, 5003, 5004, 6001, 6002],
    "2026-11-03": [1001],
    "2026-11-28": [1002, 1003, 5001, 5002, 6003],
}
deleted = [1004, 1005]
trigger_drift_open = [1001, 2004]
namespace_defect_rules = 17       # "17 of the 26 rules below fired on two unrelated conditions"
namespace_defect_base = 26
n_corrected = sum(len(v) for v in corrected.values())
n_rules_ever = n_s19 + len(deleted)            # 32 rules have existed in the table
frac_corrected = (n_corrected + len(deleted)) / n_rules_ever   # 1004/1005 were corrected, then deleted
# rules whose action was changed at least once, as a fraction of today's table
frac_today = n_corrected / n_s19

# ---- 3. OBCPs
obcps = []
for f in sorted((CFG / "obcp").glob("*.yaml")):
    p = yaml.safe_load(f.read_text(encoding="utf-8"))["procedure"]
    obcps.append(dict(id=p["id"], name=p["name"], steps=len(p["steps"]),
                      duration_s=sum(s.get("delay_s", 0) for s in p["steps"])))

# ---- problem answers
n_level2 = sum(1 for r in rules if r["level"] == 2)
tc_all_l2_persist = 2 * n_rules + 2 * (n_persist + (n_level2 - sum(1 for r in rules if r["level"] == 2 and "persist_s" in r))) + 2 * n_gated + n_onclear
p_escape_100 = 1 - (1 - 2.0 ** -16) ** 100

# ---- 4. CRC-16 undetected random error probability (ideal 16-bit check)
p_crc16 = 2.0 ** -16

out = dict(fdir_rules=n_rules, fdir_problems=problems, threshold_refs=refs, gated=n_gated,
           persist=n_persist, on_clear=n_onclear, levels=levels, actions=actions,
           decision_cov_min_cases=tc_min, s19_rules=n_s19, s19_enabled=n_s19_en,
           s19_kinds=kinds, s19_corrected=n_corrected, s19_ever=n_rules_ever,
           s19_frac_corrected_ever=frac_corrected, s19_frac_corrected_today=frac_today,
           s19_trigger_drift_open=trigger_drift_open, s19_namespace=(namespace_defect_rules, namespace_defect_base),
           s12_monitors=len(s12), obcps=obcps, p_crc16=p_crc16, n_level2=n_level2, tc_all_l2_persist=tc_all_l2_persist, p_escape_100=p_escape_100)
def main():
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1)); sys.exit()
    print(f"FDIR rules {n_rules}; problems {problems or 'none'}")
    for ref in refs: print("  threshold_ref", ref)
    print(f"gated {n_gated}, persist {n_persist}, on_clear {n_onclear}, levels {levels}")
    print(f"actions {actions}")
    print(f"minimum decision-coverage cases for the table logic: {tc_min}")
    print(f"S19 rules {n_s19} ({n_s19_en} enabled), kinds {kinds}; S12 monitors {len(s12)}")
    print(f"S19: {n_corrected} of today's {n_s19} rules had their action corrected ({frac_today:.2f}); with 1004/1005 (corrected then deleted) {n_corrected+len(deleted)} of {n_rules_ever} rules ever ({frac_corrected:.2f})")
    print(f"open trigger drift {trigger_drift_open}; namespace defect hit {namespace_defect_rules}/{namespace_defect_base} = {namespace_defect_rules/namespace_defect_base:.2f}")
    for o in obcps: print("  OBCP", o)
    print(f"problems: level-2 rules {n_level2}; cases if all level-2 persistent {tc_all_l2_persist}; P(>=1 of 100 corrupted loads escapes CRC-16) {p_escape_100:.5f}")
    print(f"CRC-16 undetected random-error probability {p_crc16:.3e} (1 in {int(1/p_crc16)})")


if __name__ == "__main__":
    main()
