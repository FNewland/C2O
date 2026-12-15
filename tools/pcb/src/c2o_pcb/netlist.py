"""Board connectivity from YAML: parts, pins and nets -> KiCad netlist, BOM and checks.

The board is described once, in a ``c2o.pcb.board/1`` case file (parts with their pins and
the net on each pin). From it the tool writes

* a KiCad netlist (``.net``, S-expression ``(export (version "E") ...)``, read by KiCad 6 to 10
  with *File > Import > Netlist* in the board editor);
* a BOM in CSV, grouped by part number, value and footprint;
* the connectivity checks a schematic ERC would make on a netlist: duplicate references, a pin
  on two nets, single-node nets, declared pins left unconnected, nets named in the power tree
  but missing from the board.

``via_skidl`` builds the same netlist with SKiDL (MIT, optional) as the independent route; the
tests compare the two connectivity maps. A part entry with ``for_each`` is a template repeated
for each item, with ``{name}`` fields filled from the item (one line of a power distribution
module, repeated for each line).

Pin numbers and footprints in the EOSAT-1 example are illustrative [ASSUMPTION] until the
KiCad symbols of the selected parts are attached (P2: symbol and footprint libraries).
"""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from datetime import date

from . import sexpr

NC = ("NC", "nc", None)


@dataclass
class Part:
    ref: str
    value: str
    footprint: str = ""
    pins: dict[str, str | None] = field(default_factory=dict)   # pin number -> net (None/NC = no connect)
    part: str = ""                    # manufacturer part or description
    mfr: str = ""
    dcl: str = ""                     # line of the declared components list it belongs to
    fields: dict[str, str] = field(default_factory=dict)


@dataclass
class Board:
    name: str
    parts: list[Part]
    single_node_ok: tuple[str, ...] = ()

    def nets(self) -> dict[str, list[tuple[str, str]]]:
        out: dict[str, list[tuple[str, str]]] = {}
        for p in self.parts:
            for pin, net in p.pins.items():
                if net in NC:
                    continue
                out.setdefault(net, []).append((p.ref, str(pin)))
        return dict(sorted(out.items()))

    def connectivity(self) -> dict[str, frozenset]:
        return {n: frozenset(nodes) for n, nodes in self.nets().items()}

    def check(self, power_nets: list[str] | None = None) -> list[dict]:
        """Findings: list of {code, severity, message}."""
        f = []
        refs = [p.ref for p in self.parts]
        for r in sorted({r for r in refs if refs.count(r) > 1}):
            f.append({"code": "duplicate_ref", "severity": "error", "message": r})
        for p in self.parts:
            if not p.pins:
                f.append({"code": "no_pins", "severity": "error", "message": p.ref})
            for pin, net in p.pins.items():
                if net is None:
                    f.append({"code": "unconnected_pin", "severity": "error",
                              "message": f"{p.ref} pin {pin} has no net (write NC if intended)"})
            if not p.footprint:
                f.append({"code": "no_footprint", "severity": "warning", "message": p.ref})
        for net, nodes in self.nets().items():
            if len(nodes) < 2 and net not in self.single_node_ok:
                f.append({"code": "single_node_net", "severity": "error",
                          "message": f"{net} connects only {nodes[0][0]} pin {nodes[0][1]}"})
        for n in power_nets or []:
            if n not in self.nets():
                f.append({"code": "power_net_missing", "severity": "error",
                          "message": f"power-tree net {n} is not on the board"})
        return f


def expand(parts_spec: list[dict]) -> list[dict]:
    """Expand ``for_each`` templates: every string value is ``str.format``-ed with the item."""
    out = []

    def fill(x, item):
        if isinstance(x, str):
            return x.format(**item)
        if isinstance(x, dict):
            return {fill(k, item) if isinstance(k, str) else k: fill(v, item) for k, v in x.items()}
        if isinstance(x, list):
            return [fill(v, item) for v in x]
        return x
    for spec in parts_spec:
        if "for_each" in spec:
            tmpl = {k: v for k, v in spec.items() if k != "for_each"}
            for item in spec["for_each"]:
                out.append(fill(tmpl, item))
        else:
            out.append(spec)
    return out


PART_KEYS = {"ref", "value", "footprint", "pins", "part", "mfr", "dcl", "fields", "for_each"}


def board_from_spec(name: str, parts_spec: list[dict], single_node_ok=()) -> Board:
    parts = []
    for d in expand(parts_spec):
        unknown = set(d) - PART_KEYS
        if unknown:
            raise ValueError(f"part {d.get('ref')}: unknown keys {sorted(unknown)}")
        pins = {str(k): (None if v is None else ("NC" if str(v) in ("NC", "nc") else str(v)))
                for k, v in (d.get("pins") or {}).items()}
        parts.append(Part(str(d["ref"]), str(d.get("value", "")), d.get("footprint", ""), pins,
                          d.get("part", ""), d.get("mfr", ""), d.get("dcl", ""),
                          {str(k): str(v) for k, v in (d.get("fields") or {}).items()}))
    return Board(name, parts, tuple(single_node_ok))


# ---------------------------------------------------------------- KiCad netlist
def kicad_netlist(board: Board, source: str = "", tool: str = "c2o_pcb") -> str:
    q = sexpr.q
    lines = ['(export (version "E")', "  (design", f"    (source {q(source or board.name)})",
             f"    (date {q(date.today().isoformat())})", f"    (tool {q(tool)}))", "  (components"]
    for p in sorted(board.parts, key=lambda x: _refkey(x.ref)):
        lines.append(f"    (comp (ref {q(p.ref)})")
        lines.append(f"      (value {q(p.value)})")
        if p.footprint:
            lines.append(f"      (footprint {q(p.footprint)})")
        flds = dict(p.fields)
        if p.part:
            flds.setdefault("MPN", p.part)
        if p.mfr:
            flds.setdefault("Manufacturer", p.mfr)
        if p.dcl:
            flds.setdefault("DCL", p.dcl)
        if flds:
            lines.append("      (fields")
            for k, v in flds.items():
                lines.append(f"        (field (name {q(k)}) {q(v)})")
            lines.append("      )")
        lines.append(f"      (libsource (lib {q('c2o_pcb')}) (part {q(p.value or p.ref)}) (description {q(p.part)}))")
        lines.append(f'      (sheetpath (names "/") (tstamps "/")))')
    lines.append("  )")
    lines.append("  (nets")
    for code, (net, nodes) in enumerate(board.nets().items(), start=1):
        lines.append(f"    (net (code {q(code)}) (name {q(net)})")
        for ref, pin in sorted(nodes, key=lambda x: (_refkey(x[0]), _pinkey(x[1]))):
            lines.append(f"      (node (ref {q(ref)}) (pin {q(pin)}))")
        lines[-1] += ")"
    lines.append("  )")
    lines.append(")")
    return "\n".join(lines) + "\n"


def read_netlist(text: str) -> dict[str, frozenset]:
    """Connectivity {net: {(ref, pin)}} of a KiCad netlist (version D or E), unnamed and
    single-pin unconnected nets dropped."""
    tree = sexpr.parse(text)
    nets = sexpr.find(tree, "nets")
    out = {}
    for n in sexpr.find_all(nets, "net"):
        name = sexpr.find(n, "name")[1]
        nodes = frozenset((sexpr.find(x, "ref")[1], sexpr.find(x, "pin")[1]) for x in sexpr.find_all(n, "node"))
        if name.startswith("unconnected-") or name.startswith("Net-(") and len(nodes) < 2:
            continue
        out[name.lstrip("/")] = nodes
    return out


def _refkey(ref: str):
    import re
    m = re.match(r"([A-Za-z_]+)(\d*)", ref)
    return (m.group(1), int(m.group(2)) if m and m.group(2) else 0, ref) if m else (ref, 0, ref)


def _pinkey(pin: str):
    return (0, int(pin), "") if pin.isdigit() else (1, 0, pin)


# ---------------------------------------------------------------- BOM
def bom_rows(board: Board) -> list[dict]:
    groups: dict[tuple, list[str]] = {}
    info: dict[tuple, Part] = {}
    for p in board.parts:
        key = (p.part, p.value, p.footprint, p.mfr)
        groups.setdefault(key, []).append(p.ref)
        info[key] = p
    rows = []
    for key, refs in sorted(groups.items(), key=lambda kv: _refkey(sorted(kv[1], key=_refkey)[0])):
        p = info[key]
        refs = sorted(refs, key=_refkey)
        rows.append({"refs": " ".join(refs), "qty": len(refs), "value": p.value, "footprint": p.footprint,
                     "part": p.part, "manufacturer": p.mfr, "dcl": p.dcl})
    return rows


def bom_csv(board: Board) -> str:
    buf = io.StringIO()
    rows = bom_rows(board)
    w = csv.DictWriter(buf, fieldnames=list(rows[0]) if rows else ["refs"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def dcl_counts(board: Board) -> dict[str, int]:
    out: dict[str, int] = {}
    for p in board.parts:
        if p.dcl:
            out[p.dcl] = out.get(p.dcl, 0) + 1
    return out


# ---------------------------------------------------------------- SKiDL route (optional)
def via_skidl(board: Board) -> str:
    """The same netlist generated by SKiDL (MIT). Raises ImportError when SKiDL is absent.

    SKiDL writes a log, an ERC file and a part library next to the running script; the work is
    done in a temporary directory so nothing is left in the caller's folder."""
    import logging
    import os
    import tempfile
    import warnings
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory(prefix="c2o_pcb_skidl_") as tmp:
        os.chdir(tmp)
        logging.disable(logging.WARNING)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                from skidl import KICAD8, SKIDL, Circuit, Net, Part as SPart, Pin
            circ = Circuit()
            parts = {}
            for p in board.parts:
                pins = [Pin(num=str(k), name=str(k)) for k in p.pins]
                sp = SPart(name=p.value or p.ref, tool=SKIDL, pins=pins, circuit=circ,
                           footprint=p.footprint or "x:x")
                sp.ref = p.ref
                parts[p.ref] = sp
            for net, nodes in board.nets().items():
                n = Net(net, circuit=circ)
                for ref, pin in nodes:
                    n += next(x for x in parts[ref].pins if str(x.num) == pin)
            path = os.path.join(tmp, "board.net")
            circ.generate_netlist(tool=KICAD8, file_=path)
            with open(path, encoding="utf-8") as fh:
                return fh.read()
        finally:
            logging.disable(logging.NOTSET)
            os.chdir(cwd)


# ------------------------------------------------------------------ serial buses (added 2026-12-15)
def bus_types() -> dict:
    """The bus type rows of ``data/bus_types.yaml`` (i2c, uart, spi, can, rs422)."""
    import yaml
    from pathlib import Path
    doc = yaml.safe_load((Path(__file__).resolve().parent / "data" / "bus_types.yaml").read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.pcb.bus_types/1":
        raise ValueError("data/bus_types.yaml: schema must be c2o.pcb.bus_types/1")
    return doc["types"]


def check_buses(board: "Board", buses: list[dict]) -> list[dict]:
    """Findings for the declared buses of a board: ``{name, type, nets: {role: net}}``.

    Reported: an unknown type or role (error), a role of the type with no net (error), a net
    that is not on the board (error), a bus net with fewer than two nodes (warning)."""
    types = bus_types()
    nets = board.nets()
    out = []
    for i, b in enumerate(buses or []):
        name = str(b.get("name", f"buses[{i}]"))
        bad = set(b) - {"name", "type", "nets", "note"}
        if bad:
            out.append({"code": "bus_keys", "severity": "error", "message": f"{name}: unknown keys {sorted(bad)}"})
            continue
        typ = b.get("type")
        if typ not in types:
            out.append({"code": "bus_type", "severity": "error",
                        "message": f"{name}: unknown bus type {typ!r}; known: {sorted(types)}"})
            continue
        t = types[typ]
        given = dict(b.get("nets") or {})
        allowed = set(t["roles"]) | set(t.get("optional_roles", []))
        rep = tuple(t.get("repeated_roles", []))
        for role in t["roles"]:
            if role not in given:
                out.append({"code": "bus_role_missing", "severity": "error",
                            "message": f"{name} ({typ}): no net for {role}"})
        if rep and not any(r.rstrip("0123456789") in rep for r in given):
            out.append({"code": "bus_role_missing", "severity": "error",
                        "message": f"{name} ({typ}): no net for {rep[0]}"})
        for role, net in given.items():
            if role not in allowed and role.rstrip("0123456789") not in rep:
                out.append({"code": "bus_role", "severity": "error",
                            "message": f"{name} ({typ}): {role} is not a role of the type"})
            elif net not in nets:
                out.append({"code": "bus_net", "severity": "error",
                            "message": f"{name} ({typ}): net {net} for {role} is not on the board"})
            elif len(nets[net]) < 2:
                out.append({"code": "bus_single_node", "severity": "warning",
                            "message": f"{name} ({typ}): net {net} for {role} has one node"})
    return out
