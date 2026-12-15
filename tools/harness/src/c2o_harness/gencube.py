"""What the harness tool reads from a GenCube mission through ``c2o_core.parts``.

GenCube is optional. Each function here raises ``c2o_core.parts.PartsUnavailable`` with the
install line when it is not installed; nothing else in this package imports this module, so
the tool runs as before without it.

* :func:`part_interface`: the connectors, pin tables, ports, buses and grounding class of one
  selected part, with what is still to upload. A pin table of the private tier is counted and
  not listed (the field and its tier are named instead).
* :func:`fixed_pins`: a part's connector pin table in the form of the case key ``pins``, ready
  for the user to map each pin to a net and role.
* :func:`stack_check`: GenCube's stack conflict check for a stack of the mission.
"""
from __future__ import annotations

from ._core import c2o_core  # noqa: F401  (locates the core)
from c2o_core import parts


def part_interface(mission, designator: str) -> dict:
    """Interfaces of ``mission.parts[designator]`` as plain data."""
    if designator not in mission.parts:
        raise parts.PartsError(f"no designator {designator!r}; designators: {sorted(mission.parts)}")
    p = mission.parts[designator]
    conns = {}
    for key in (["stack"] if p.record.stack.pins or p.record.stack.type not in ("none", "unknown") else []) \
            + sorted(p.connectors):
        rec = p.connector(key)
        table = p.pins(key)
        private = sum(1 for e in table.values() if e["tier"] == "private")
        conns[key] = {"type": getattr(rec, "type", None), "pins_recorded": len(table),
                      "pins_private": private,
                      # public rows only: a private table is used by a calculation, never printed
                      "pins": {pin: e for pin, e in table.items() if e["tier"] != "private"}}
    return {"designator": designator, "part": p.id,
            "connectors": conns,
            "ports": {n: {"port_class": port.port_class.value, "connector": port.connector}
                      for n, port in p.ports.items()},
            "buses": [{"type": b.type.value, "instance": b.instance, "connector": b.connector,
                       "termination": b.termination.value, "pullups": b.pullups.value} for b in p.buses],
            "grounding_class": p.grounding_class,
            "to_upload": p.completeness(["pins", "electrical_limits", "grounding"])}


def fixed_pins(mission, designator: str, connector: str) -> dict:
    """A connector's recorded pin table as a skeleton for the case key ``pins``:
    ``{pin: {net: "", role: "", name: <maker's signal name or function>}}``. The user fills in
    net and role; ``name`` is kept for the reader. Pins with non-numeric names (the stack
    header's H1-1) are returned as they are and need the user's own numbering."""
    table = mission.parts[designator].pins(connector)
    return {pin: {"net": "", "role": "", "name": e["vendor_name"] or e["function"]} for pin, e in table.items()}


def stack_check(mission, stack: str | None = None, lang: str = "en") -> dict:
    """GenCube's stack conflict check as rows (severity, code, pin, parts, text)."""
    result = mission.stack_check(stack)
    rows = parts.stack_findings(result, lang)
    return {"profile": mission.profile.id, "boards": [p.designator for p in mission.stack(stack)],
            "findings": rows,
            "errors": sum(1 for r in rows if r["severity"] == "error"),
            "warnings": sum(1 for r in rows if r["severity"] == "warning")}
