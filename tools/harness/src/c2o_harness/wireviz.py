"""Harness drawing input for WireViz and the run of WireViz as an external program.

WireViz (https://github.com/wireviz/WireViz) is GPL-3.0. It is never imported: this module
writes a WireViz YAML file (plain data) and, when the ``wireviz`` executable and Graphviz
are on PATH, runs it through ``c2o_core.external.run_external`` (TOOL_MAP principle 8).
Tested with WireViz 0.4.1 and Graphviz 2.43.

One WireViz connector per unit connector (the harness-side plug, designator
``<unit>-<connector>``), one WireViz cable per net segment (its conductors, gauge, length,
colours, shield), one connection set per conductor.
"""
from __future__ import annotations

import csv
import io
import re
from pathlib import Path

import yaml

from ._core import external
from .model import Harness


def designator(unit: str, conn: str) -> str:
    return f"{unit}-{conn}"


def to_yaml(h: Harness) -> str:
    conns = {}
    for ref, al in h.allocations.items():
        if not al.pins:
            continue
        u, _, c = ref.partition(".")
        fam = h.conn(ref).family
        labels = []
        for p in range(1, al.size + 1):
            if p in al.pins:
                net, rk = al.pins[p]
                labels.append(f"{net}.{rk}")
            else:
                labels.append("KO" if p in al.keepout else "NC")
        d = {"type": fam.name, "subtype": "plug", "pincount": al.size, "pinlabels": labels}
        if fam.layout == "coax":
            d = {"type": fam.name, "subtype": "plug", "style": "simple", "pincount": 1,
                 "pinlabels": labels}
        conns[designator(u, c)] = d
    cables = {}
    connections = []
    groups: dict[tuple[str, int], list] = {}
    for c in h.conductors:
        groups.setdefault((c.net, c.seg), []).append(c)
    for (net, seg), cs in groups.items():
        n = h.nets[net]
        name = f"{net}" if len(n.ends) == 2 else f"{net}-{seg + 1}"
        length = round(max(c.length_m for c in cs), 3)
        cab = {"wirecount": len(cs), "length": length, "colors": [c.colour for c in cs],
               "wirelabels": [f"{c.id} {c.role}" for c in cs]}
        if cs[0].coax:
            cab.update({"category": "bundle", "type": "coax"})   # listed as "Wire, coax" in the BOM
            cab.pop("wirelabels")
        else:
            cab["gauge"] = f"{cs[0].awg} AWG"
            if n.twisted:
                cab["type"] = "twisted pair" if len(cs) == 2 else "twisted"
        if n.shielded and not cs[0].coax:
            cab["shield"] = True
        cables[name] = cab
        for i, c in enumerate(cs, start=1):
            connections.append([{designator(c.a[0], c.a[1]): [c.a[2]]}, {name: [i]},
                                {designator(c.b[0], c.b[1]): [c.b[2]]}])
    doc = {"metadata": {"title": h.title, "generator": "c2o-harness"},
           "connectors": conns, "cables": cables, "connections": connections}
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True)


def available() -> bool:
    return external.which("wireviz") is not None and external.which("dot") is not None


def run(h: Harness, out_dir: str | Path, name: str = "harness", formats: str = "st",
        timeout: float = 300.0):
    """Write ``<name>.yml`` and run ``wireviz -f <formats>`` on it in ``out_dir``.

    Returns the ``RunResult`` (program path and version in ``.provenance()``)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    src = f"{name}.yml"
    (out_dir / src).write_text(to_yaml(h), encoding="utf-8")
    return external.run_external(["wireviz", "-f", formats, src], inputs=None, timeout=timeout,
                                 workdir=out_dir, version_args=("--version",))


def bom_wire_length(tsv_text: str) -> tuple[float, int]:
    """Total conductor length (m) and cable count from a WireViz ``.bom.tsv``: sum of
    (quantity x wire count) over the "Cable" rows plus the "Wire" rows (coax), an
    independent route for the routed lengths."""
    total, n = 0.0, 0
    for row in csv.DictReader(io.StringIO(tsv_text), delimiter="\t"):
        desc = row.get("Description", "")
        if not (desc.startswith("Cable") or desc.startswith("Wire")):
            continue
        m = re.search(r"(\d+) x", desc)
        count = int(m.group(1)) if m else 1
        total += float(row["Qty"]) * count
        n += len([d for d in row.get("Designators", "").split(",") if d.strip()])
    return total, n
