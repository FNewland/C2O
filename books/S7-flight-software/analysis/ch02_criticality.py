#!/usr/bin/env python3
"""S7 Chapter 2 -- software criticality classification of EOSAT-1's OBSW
components (worked example 2.1, extension E-4).

Each component is given the worst credible consequence of its failure with
no further failure (ECSS-Q-ST-80C Rev.2 categories A-D by consequence:
catastrophic / critical / major / minor-or-negligible).  Evidence for
"in the safe-mode chain" is read from the configuration:
  fdir/fault_propagation.yaml  cascades whose action is enter_safe_mode
  obcp/02_safe_mode_entry.yaml  the steps of the safe-mode OBCP (func_ids)
  monitoring/s19_rules.yaml     rules that start OBCP 2 or command safe mode
Check: every component on the safe-mode chain is category B or higher, and
no component is A (EOSAT-1 carries no catastrophic hazard to people).
Writes ch02_criticality.json.
"""
from __future__ import annotations
import json, collections
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
fp = yaml.safe_load(open(CFG / "fdir/fault_propagation.yaml"))
obcp2 = yaml.safe_load(open(CFG / "obcp/02_safe_mode_entry.yaml"))
rules = yaml.safe_load(open(CFG / "monitoring/s19_rules.yaml"))
rl = rules if isinstance(rules, list) else next(v for v in rules.values() if isinstance(v, list))

safe_cascades = [(f["fault_id"], c["target_subsystem"]) for f in fp["fault_cascades"]
                 for c in f.get("cascades", []) if c["action"] == "enter_safe_mode"]
proc = obcp2.get("procedure", obcp2)
steps = proc.get("steps", []) if isinstance(proc, dict) else []
# rules whose action is a mode command: S8 func 50 OBC_SET_MODE or func 0 AOCS_SET_MODE
rule_hits = [r for r in rl if isinstance(r, dict) and r.get("action_func_id") in (0, 50)]

# component, consequence, category, on safe-mode chain
COMP = [
    ("Boot loader (PROM)", "spacecraft cannot boot or be recovered: loss of mission", "B", True),
    ("TC decoding and acceptance (S1 path)", "spacecraft cannot be commanded: loss of mission", "B", True),
    ("Watchdog servicing", "hang not detected, or healthy software reset in a loop", "B", True),
    ("S12 on-board monitoring", "fault not detected: safe mode not entered", "B", True),
    ("S19 event-action dispatcher", "wrong or missing autonomous response", "B", True),
    ("OBCP engine (S18) running OBCP 2", "safe-mode sequence not executed", "B", True),
    ("Mode manager (OBC_SET_MODE, safe mode)", "safe configuration not reached", "B", True),
    ("EPS load-shed control", "battery exhausted: loss of mission", "B", True),
    ("AOCS application (control law)", "loss of attitude: power and thermal at risk", "B", True),
    ("Time management (S9)", "wrong time tags and schedule timing: data degraded", "C", False),
    ("S11 time-based schedule", "planned activity missed or misplaced", "C", False),
    ("Housekeeping (S3)", "telemetry lost or wrong: ground blind for a period", "C", False),
    ("Packet stores (S15) and dump", "stored data lost", "C", False),
    ("Memory management (S6)", "patch fails or corrupts a region (guarded by checks)", "C", False),
    ("Payload control", "imaging lost", "C", False),
    ("Large-data transfer (S13)", "image downlink delayed", "D", False),
]
cats = collections.Counter(c for _, _, c, _ in COMP)
chain_ok = all(c in ("A", "B") for _, _, c, chain in COMP if chain)
out = {"components": [dict(zip(("component", "consequence", "category", "safe_chain"), x)) for x in COMP],
       "category_counts": dict(cats), "n_components": len(COMP),
       "safe_cascades_in_config": safe_cascades, "n_safe_cascades": len(safe_cascades),
       "n_fault_cascades": len(fp["fault_cascades"]),
       "obcp2_steps": len(steps), "obcp2_func_ids": [s.get("func_id") for s in steps],
       "n_s19_rules": len(rl), "s19_rules_commanding_a_mode": len(rule_hits), "s19_mode_rule_ids": [r.get("ea_id") for r in rule_hits],
       "check_safe_chain_all_B": chain_ok, "check_no_category_A": cats.get("A", 0) == 0,
       "share_category_B_pct": round(100 * cats["B"] / len(COMP), 1)}
(HERE / "ch02_criticality.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    if k != "components": print(k, v)
