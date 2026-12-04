"""The MCS canonical procedure form (dialect 2, ``schema_version: 1``) as published in
``sim/docs/PROCEDURE_SCHEMA.md`` section 2: a clean-room checker written from that
document, not from the simulator's code (TOOL_MAP principle 8).

Step kinds: ``command``, ``wait``, ``tlm_check``, ``go_nogo``, ``note``, plus the
branching kinds ``label`` and ``branch`` that the shipped cards use. Extra keys
are allowed and carried through (the schema preserves them); this tool adds
``ref`` (step-table number), ``card_step`` and ``ait`` (what the step came from).

The tests also run the simulator's own validator as a separate process and
require both to accept every generated procedure.
"""
from __future__ import annotations

SCHEMA_VERSION = 1
STEP_TYPES = ("command", "wait", "tlm_check", "go_nogo", "note", "label", "branch")
OPERATORS = ("==", "=", "!=", ">", "<", ">=", "<=", "eq", "ne", "gt", "lt", "ge", "le")
RUNNER_ARG_KEYS = ("sid", "store_id", "param_id", "value", "address", "data", "parameters")


def validate(steps: list[dict]) -> list[str]:
    """Problems with a canonical step list; empty means the list is well formed."""
    problems: list[str] = []
    labels = {s.get("name") for s in steps if s.get("type") == "label"}
    for i, s in enumerate(steps, 1):
        where = f"step {i}" + (f" ({s['ref']})" if s.get("ref") else "")
        kind = s.get("type")
        if kind not in STEP_TYPES:
            problems.append(f"{where}: unknown step type {kind!r}")
            continue
        if kind == "command":
            for k in ("service", "subtype"):
                if not isinstance(s.get(k), int):
                    problems.append(f"{where}: command needs an integer {k}")
            if s.get("data_hex"):
                try:
                    bytes.fromhex(s["data_hex"])
                except ValueError:
                    problems.append(f"{where}: data_hex is not hex")
            if "params" in s and not all(isinstance(p, int) and 0 <= p <= 255 for p in s["params"]):
                problems.append(f"{where}: params must be uint8 integers")
            if isinstance(s.get("verify"), dict):
                problems += _condition(s["verify"], where + " verify", "operator")
        elif kind == "wait":
            sec = s.get("seconds")
            if not isinstance(sec, (int, float)) or sec < 0:
                problems.append(f"{where}: wait needs non-negative seconds")
        elif kind in ("tlm_check", "branch"):
            problems += _condition(s, where, "condition")
            if kind == "branch":
                tg = [s.get("on_true"), s.get("on_false")]
                if not any(tg):
                    problems.append(f"{where}: branch needs on_true or on_false")
                problems += [f"{where}: unknown label {t!r}" for t in tg if t and t not in labels]
        elif kind == "go_nogo":
            if not str(s.get("label") or s.get("description") or "").strip():
                problems.append(f"{where}: go_nogo needs a label")
        elif kind == "label":
            if not str(s.get("name") or "").strip():
                problems.append(f"{where}: label needs a name")
    return problems


def _condition(c: dict, where: str, opkey: str) -> list[str]:
    out = []
    if not str(c.get("parameter") or "").strip():
        out.append(f"{where}: needs a parameter")
    op = c.get(opkey) or "=="
    if op not in OPERATORS:
        out.append(f"{where}: unknown comparison {op!r}")
    t = c.get("timeout_s", 30.0)
    if not isinstance(t, (int, float)) or t <= 0:
        out.append(f"{where}: timeout_s must be positive")
    return out


def describe(s: dict) -> str:
    """One line of text for a step (procedure step table, as-run report)."""
    k = s.get("type")
    if k == "command":
        head = f"TC[{s.get('service')},{s.get('subtype')}]"
        return f"{head} {s.get('description', '')}".strip()
    if k == "tlm_check":
        return f"{s['parameter']} {s.get('condition', '==')} {s.get('value')} within {s.get('timeout_s', 30):g} s"
    if k == "wait":
        return f"wait {s.get('seconds'):g} s"
    if k == "go_nogo":
        return f"GO/NO-GO: {s.get('label', '')}"
    if k == "label":
        return f"label {s.get('name')}"
    if k == "branch":
        return (f"if {s.get('parameter')} {s.get('condition')} {s.get('value')} -> {s.get('on_true')}"
                f" else {s.get('on_false')}")
    return str(s.get("text", ""))


def compare(measured, op: str, value) -> bool:
    """Evaluate ``measured <op> value`` (numbers compared as floats)."""
    op = {"=": "==", "eq": "==", "ne": "!=", "gt": ">", "lt": "<", "ge": ">=", "le": "<="}.get(op, op)
    try:
        a, b = float(measured), float(value)
    except (TypeError, ValueError):
        a, b = str(measured), str(value)
    return {"==": a == b, "!=": a != b, ">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[op]
