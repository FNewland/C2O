"""Seeders: se_trace input files written from upstream outputs.

* :func:`mass_budget_from_spacecdf` - SpaceCDF ``GET /api/studies/{id}/rollup`` (JSON) to a
  ``c2o.se_trace.budget/1`` mass budget (WORKFLOW_AND_NAVIGATION.md edge 4).
* :func:`dv_budget_from_dvbud` - the lines of a ``c2o-dvbud`` budget result to a delta-V
  capability budget (edge 12).
* :func:`evidence_from_ait_kit` - an ``ait_kit report`` evidence file
  (``c2o.ait_kit.evidence/1``) to ``c2o.se_trace.evidence/1`` (edge 22).

Each returns a plain mapping ready for ``yaml.safe_dump`` and a list of provenance rows
(``output``, ``value``, ``unit``, ``into``) for ``seeded_from``. Nothing here imports
SpaceCDF or another tool: the inputs are the files those tools write.
"""
from __future__ import annotations

from typing import Any

PHASE_OF_GATE = {"mdr": "A", "prr": "A", "srr": "A", "pdr": "B", "cdr": "C", "ar": "D"}
REVIEW_OF_GATE = {"mdr": "SRR", "prr": "SRR", "srr": "SRR", "pdr": "PDR", "cdr": "CDR", "ar": "AR"}


def mass_budget_from_spacecdf(rollup: dict, *, title: str, policy: str = "d1_table_8_4",
                              propellant: Any = None, propellant_source: str = "") -> tuple[dict, list[dict]]:
    """A mass budget from a SpaceCDF roll-up.

    Each unit of ``rollup["mass"]["units"]`` becomes one item with its current best estimate
    and its maturity category; the harness estimate becomes one more item; the allocation is
    the roll-up's limit. ``propellant`` (a quantity string or an ``{eosat1: ...}`` reference)
    is passed through. The snapshot is the roll-up's gate.
    """
    mass = rollup.get("mass") or {}
    units = mass.get("units") or []
    if not units or mass.get("limit_kg") is None:
        raise ValueError("the roll-up has no mass units or no mass limit")
    gate = str(rollup.get("gate") or "srr").lower()
    phase = PHASE_OF_GATE.get(gate, "A")
    rows: list[dict] = []
    items = []
    for u in units:
        cbe = float(u["cbe"])
        cat = str(u.get("category") or "C").upper()
        name = f'{u["name"]} x{u["quantity"]}' if int(u.get("quantity") or 1) > 1 else str(u["name"])
        items.append({"name": name, "cbe": f"{cbe:g} kg", "category": {phase: cat},
                      "source": f"SpaceCDF roll-up unit (category from {u.get('category_from', 'the study')})"})
        rows.append({"output": f"rollup.mass.units[{u['name']}].cbe", "value": cbe, "unit": "kg",
                     "into": f"items[name={name}].cbe"})
    if mass.get("harness_kg"):
        h = float(mass["harness_kg"])
        items.append({"name": "harness (SpaceCDF estimate)", "cbe": f"{h:g} kg", "category": {phase: "D"},
                      "source": "SpaceCDF roll-up harness_kg"})
        rows.append({"output": "rollup.mass.harness_kg", "value": h, "unit": "kg",
                     "into": "items[name=harness (SpaceCDF estimate)].cbe"})
    doc: dict[str, Any] = {
        "schema": "c2o.se_trace.budget/1", "budget": "mass", "kind": "allocation", "title": title, "unit": "kg",
        "policy": policy,
        "allocation": {"value": f"{float(mass['limit_kg']):g} kg",
                       "source": f"SpaceCDF mass limit ({mass.get('limit_source', 'study')})"},
    }
    rows.append({"output": "rollup.mass.limit_kg", "value": float(mass["limit_kg"]), "unit": "kg",
                 "into": "allocation.value"})
    if propellant is not None:
        doc["propellant"] = {"value": propellant, "source": propellant_source or "given"}
    doc["snapshots"] = [{"review": REVIEW_OF_GATE.get(gate, "SRR"), "phase": phase}]
    doc["items"] = items
    return doc, rows


def dv_budget_from_dvbud(lines: list[dict], *, title: str, capability_m_s: float, capability_source: str,
                         policy: Any = "eosat1_prop_rule", review: str = "CDR", phase: str = "C",
                         maintenance: tuple[str, ...] = ("drag", "eccentricity")) -> tuple[dict, list[dict]]:
    """A delta-V capability budget from dvbud budget lines.

    ``lines``: rows with ``name`` and a delta-V in m/s under ``dv_m_s`` (or ``dv``).
    A line whose name contains one of ``maintenance`` is classed ``maintenance``, the
    others ``calculated`` (the two classes of ESA's delta-V margin guideline).
    """
    items, rows = [], []
    for ln in lines:
        dv = ln.get("dv_m_s", ln.get("dv"))
        if dv is None:
            raise ValueError(f"dvbud line without a delta-V: {ln}")
        name = str(ln["name"])
        cls = "maintenance" if any(m in name.lower() for m in maintenance) else "calculated"
        items.append({"name": name, "value": f"{float(dv):.4g} m/s", "class": cls})
        rows.append({"output": f"lines[{name}].dv_m_s", "value": float(f"{float(dv):.4g}"), "unit": "m/s",
                     "into": f"items[name={name}].value"})
    doc = {"schema": "c2o.se_trace.budget/1", "budget": "dv", "kind": "capability", "title": title, "unit": "m/s",
           "policy": policy,
           "capability": {"value": f"{float(capability_m_s):.4g} m/s", "source": capability_source},
           "snapshots": [{"review": review, "phase": phase}], "items": items}
    rows.append({"output": "capability", "value": float(f"{float(capability_m_s):.4g}"), "unit": "m/s",
                 "into": "capability.value"})
    return doc, rows


VERDICT_RESULT = {"verified": "pass", "failed": "fail"}


def evidence_from_ait_kit(doc: dict, *, requirement_map: dict[str, str] | None = None, model: str = "PFM",
                          configuration_tag: str = "") -> tuple[dict, list[dict]]:
    """``c2o.ait_kit.evidence/1`` (the ``<report>_vcd_evidence.yaml`` of ``ait_kit report``) to
    ``c2o.se_trace.evidence/1``.

    ait_kit writes one item per requirement of the procedure with a verdict (``verified``,
    ``failed``, ``incomplete``, ``no_evidence``); se_trace reads ``id``, ``requirement``,
    ``kind`` and ``result``. A verified item becomes ``pass``, a failed one ``fail``; an
    incomplete item or one without evidence is left out, because se_trace has no result for
    "not yet shown" and the VCD line then stays open. ``requirement_map`` renames ait_kit's
    procedure-level requirement ids to the ids of the requirement set (the two sets are
    written by different seats and do not share ids).
    """
    if doc.get("schema") != "c2o.ait_kit.evidence/1":
        raise ValueError(f"not an ait_kit evidence file: schema {doc.get('schema')!r}")
    rmap = requirement_map or {}
    out, rows = [], []
    for i, it in enumerate(doc.get("items") or []):
        res = VERDICT_RESULT.get(str(it.get("verdict")))
        req = rmap.get(it.get("requirement"), it.get("requirement"))
        if res is None or not req:
            continue
        ev = it.get("evidence") or {}
        entry = {"id": f"EV-AIT-{doc.get('report', 'TR')}-{i + 1:02d}", "requirement": req, "kind": "test",
                 "test": str(ev.get("procedure") or doc.get("procedure") or ""), "model": model,
                 "document": f"{doc.get('report', '')}, run {ev.get('run_id') or doc.get('run_id', '')}, "
                             f"steps {', '.join(map(str, ev.get('steps') or []))}",
                 "tool": "c2o-ait_kit report", "result": res}
        if configuration_tag:
            entry["configuration_tag"] = configuration_tag
        if doc.get("synthetic"):
            entry["note"] = "as-run data marked synthetic by ait_kit"
        out.append(entry)
        rows.append({"output": f"items[{it.get('requirement')}].verdict", "value": str(it.get("verdict")),
                     "into": f"evidence[id={entry['id']}].result"})
    return {"schema": "c2o.se_trace.evidence/1",
            "note": f"written from ait_kit report {doc.get('report', '')} ({doc.get('procedure', '')})",
            "evidence": out}, rows
