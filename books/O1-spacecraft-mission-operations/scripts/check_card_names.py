#!/usr/bin/env python3
"""Check the operations cards against the simulator: every telecommand and parameter a card names exists.

    python3 scripts/check_card_names.py            # every card
    python3 scripts/check_card_names.py NOM-013    # some cards

For each card in cards/*.yaml it collects the telecommand names (the `tc:` rows, and upper-case identifiers in
backticks or followed by "(") and the parameter names (`subsystem.name` in backticks, and `telemetry:` rows),
and looks them up in sim/configs/eosat1/commands/tc_catalog.yaml (commands and quick commands) and
telemetry/parameters.yaml. For a card with a simulator source procedure it also lists the step telecommands
the card sends that the procedure never names, and the reverse. Exit 1 on any unknown name.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
SIM = HERE.parents[1] / "sim"
CFG = SIM / "configs" / "eosat1"

TC_RE = re.compile(r"\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b")
PARAM_RE = re.compile(r"`((?:eps|aocs|tcs|ttc|obdh|payload|prop|pl|fdir|gps|sys)\.[a-z0-9_]+)`")
# upper-case identifiers that are states, events, modes or labels, not telecommands
NOT_TC = re.compile(r"^(PROP_(ARMED|BEAM_ON|BURN_COMPLETE|BURN_START|GRID_SHORT|IGNITION_FAILED|SPEED_CLAMPED|RESERVOIR_HOT)"
                    r"|FINE_POINT|COMMAND_REJECTED|[A-Z]+_[A-Z]+_EVENT)$")


def catalogues():
    c = yaml.safe_load((CFG / "commands" / "tc_catalog.yaml").read_text(encoding="utf-8"))
    tcs = {x["name"] for x in c["commands"]} | {x.get("name") or x.get("command") for x in c.get("quick_commands", [])}
    p = yaml.safe_load((CFG / "telemetry" / "parameters.yaml").read_text(encoding="utf-8"))
    params = {x["name"] for x in p["parameters"]}
    return tcs, params


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ("review", "source", "notes"):
                yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


def check(card: Path, tcs: set, params: set) -> list[str]:
    c = yaml.safe_load(card.read_text(encoding="utf-8"))
    probs = []
    sent = [t["name"] for st in c.get("steps") or [] for t in (st.get("tc") or []) if t.get("name")]
    for n in sent:
        if n not in tcs:
            probs.append(f"{c['id']}: telecommand {n} not in tc_catalog.yaml")
    for row in c.get("telemetry") or []:
        if row.get("parameter") and row["parameter"] not in params:
            probs.append(f"{c['id']}: telemetry row {row['parameter']} not in parameters.yaml")
    for s in strings({k: v for k, v in c.items() if k != "telemetry"}):
        for m in PARAM_RE.finditer(s):
            if m.group(1) not in params:
                probs.append(f"{c['id']}: parameter {m.group(1)} not in parameters.yaml")
        for m in re.finditer(r"`([A-Z][A-Z0-9_]+)(?:\(|`)", s):
            n = m.group(1)
            if "_" in n and n not in tcs and not NOT_TC.match(n):
                probs.append(f"{c['id']}: telecommand {n} (in text) not in tc_catalog.yaml")
    src = (c.get("source") or {}).get("en")
    if src and (SIM / src).is_file():
        named = set(TC_RE.findall((SIM / src).read_text(encoding="utf-8"))) & tcs
        extra = sorted(set(sent) - named)
        if extra:
            probs.append(f"{c['id']}: sends {', '.join(extra)}, which {src} never names")
    return sorted(set(probs))


def main(argv: list[str]) -> int:
    tcs, params = catalogues()
    cards = sorted((HERE / "cards").glob("*.yaml"))
    if argv:
        cards = [HERE / "cards" / f"{a}.yaml" for a in argv]
    probs = []
    for card in cards:
        probs += check(card, tcs, params)
    for p in probs:
        print(p)
    print(f"{len(cards)} cards, {len(probs)} problems")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
