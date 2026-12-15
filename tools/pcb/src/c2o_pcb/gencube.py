"""What the board tool reads from a GenCube mission through ``c2o_core.parts``.

GenCube is optional: each function raises ``c2o_core.parts.PartsUnavailable`` with the install
line when it is not installed, and nothing else in this package imports this module.

* :func:`backbone_pins`: the core pins of the stack connector from the mission's backbone
  profile, with the pin current the profile assumes and the rail ranges.
* :func:`board_stack_pins`: one board's stack pin table from its part record (public rows;
  private rows are counted, never listed), with its ports and what is still to upload.
* :func:`stack_check`: GenCube's stack conflict check for a stack of the mission.
"""
from __future__ import annotations

from ._core import c2o_core  # noqa: F401  (locates the core)
from c2o_core import parts


def backbone_pins(mission) -> dict:
    prof = mission.profile
    cur = prof.get("electrical.pin_current_max")
    rails = {}
    for name in prof.record.electrical.rails:
        key = getattr(name, "value", str(name))
        try:
            lo, hi = prof.rail(key)
            rails[key] = {"min_v": lo.v, "max_v": hi.v, "status": hi.status or "open"}
        except parts.PartValueMissing:
            # the profile has not set this rail's range yet: an open row, never a pass
            rails[key] = {"min_v": None, "max_v": None, "status": "open"}
    return {"profile": prof.id, "pins": prof.pins,
            "pin_current_max_a": cur.v, "pin_current_status": cur.status or "open",
            "pin_current_tag": cur.tag, "rails": rails}


def board_stack_pins(mission, designator: str) -> dict:
    if designator not in mission.parts:
        raise parts.PartsError(f"no designator {designator!r}; designators: {sorted(mission.parts)}")
    p = mission.parts[designator]
    table = p.pins("stack")
    core = mission.profile.pins
    public = {pin: e for pin, e in table.items() if e["tier"] != "private"}
    return {"designator": designator, "part": p.id,
            "pins_recorded": len(table), "pins_private": len(table) - len(public),
            "pins": public,
            # a board pin on a core pin of the backbone with another function needs an adapter
            "differs_from_backbone": sorted(pin for pin, e in public.items()
                                            if pin in core and e["function"] != core[pin]),
            "ports": {n: {"port_class": port.port_class.value, "connector": port.connector}
                      for n, port in p.ports.items()},
            "to_upload": p.completeness(["pins", "electrical_limits"])}


def stack_check(mission, stack: str | None = None, lang: str = "en") -> dict:
    result = mission.stack_check(stack)
    rows = parts.stack_findings(result, lang)
    return {"profile": mission.profile.id, "boards": [p.designator for p in mission.stack(stack)],
            "findings": rows,
            "errors": sum(1 for r in rows if r["severity"] == "error"),
            "warnings": sum(1 for r in rows if r["severity"] == "warning")}
