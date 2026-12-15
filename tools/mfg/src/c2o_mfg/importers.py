"""BOM imports from the other tools and from open formats.

* ``kicad_csv``: the CSV that ``kicad-cli sch export bom`` writes (KiCad 8 and 9;
  default columns ``Refs,Value,Footprint,Qty,DNP``, any extra fields such as
  ``MPN``, ``Manufacturer``, ``Mass``, ``Cost`` added with ``--fields``). Column
  names are matched without regard to case and references may be separated by
  commas or spaces, so the BOM CSV of the C2O ``pcb`` tool (``refs,qty,value,
  footprint,part,manufacturer,dcl``) is read with ``pn_field: part``.
* ``kicad_xml``: the KiCad intermediate netlist XML (``kicad-cli sch export
  python-bom`` in KiCad 7, ``sch export netlist --format kicadxml`` in 8 and 9).
  Components with the same value, footprint and part-number field are grouped.
* ``harness``: a ``c2o.mfg.harness/1`` wire list (wires with type and length,
  connectors, contacts): wire length per type with a service-loop allowance,
  connector and contact counts, mass from the per-metre mass of each wire type.
* ``parts``: a ``c2o.mfg.parts/1`` file written by another tool, attached under a
  parent with quantities.

KiCad is GPL-3.0: it is never imported, only its output files are read (and the
tests run ``kicad-cli`` as an external program when it is installed).
"""
from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .dist import Dist
from .io import SchemaError, check_keys, load

IMPORT_KEYS = {"kicad_csv", "kicad_xml", "harness", "parts", "parent", "prefix", "pn_field", "mass_field",
               "cost_field", "lead", "kind", "basis", "qty", "source", "exclude_dnp", "rev", "ci"}


def _slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9.+]+", "-", s).strip("-").upper()


def expand_refs(text: str, range_delim: str = "-") -> list[str]:
    """``"R1-R3, R7"`` or ``"R1 R2"`` -> [R1, R2, R3, R7] (KiCad reference ranges)."""
    out = []
    for tok in re.split(r"[,\s]+", text.strip()):
        if not tok:
            continue
        m = re.fullmatch(rf"([A-Za-z_#]+)(\d+){re.escape(range_delim)}([A-Za-z_#]+)?(\d+)", tok) if range_delim else None
        if m and (m.group(3) in (None, m.group(1))):
            a, b = int(m.group(2)), int(m.group(4))
            out += [f"{m.group(1)}{i}" for i in range(a, b + 1)]
        else:
            out.append(tok)
    return out


def _group_rows(rows: list[dict], imp: dict, where: str):
    """rows: [{refs: [...], value, footprint, fields: {...}, dnp: bool}] -> parts, lines."""
    from .bom import Line, Part
    from .quantities import days, mass_kg
    parent = imp.get("parent")
    if not parent:
        raise SchemaError(f"{where}: give parent (the PN of the board assembly)")
    prefix = str(imp.get("prefix", parent))
    pn_field = imp.get("pn_field", "MPN")
    groups: dict[tuple, dict] = {}
    for r in rows:
        if r.get("dnp") and imp.get("exclude_dnp", True):
            continue
        low = {k.lower(): v for k, v in r["fields"].items()}
        mpn = r["fields"].get(pn_field, low.get(str(pn_field).lower(), ""))
        key = (r["value"], r["footprint"], mpn)
        g = groups.setdefault(key, {"refs": [], "row": r})
        g["refs"] += r["refs"]
    parts, lines = [], []
    lead = (Dist.parse(imp["lead"], scale=lambda v: days(v, where), where=f"{where}.lead")
            if imp.get("lead") is not None else None)
    for (value, fp, mpn), g in sorted(groups.items(), key=lambda kv: sorted(kv[1]["refs"])[0]):
        f = {k.lower(): v for k, v in g["row"]["fields"].items()}
        pn = f"{prefix}-{_slug(mpn)}" if mpn else f"{prefix}-{_slug(value)}-{_slug(fp.split(':')[-1])}"
        m = f.get(str(imp.get("mass_field", "Mass")).lower())
        c = f.get(str(imp.get("cost_field", "Cost")).lower())
        refs = sorted(g["refs"], key=lambda s: (re.sub(r"\d+", "", s), int(re.sub(r"\D", "", s) or 0)))
        parts.append(Part(pn=pn, name=f"{value} {fp.split(':')[-1]}".strip(), kind=str(imp.get("kind", "buy")),
                          supplier=f.get("manufacturer", ""), supplier_pn=mpn,
                          mass_kg=mass_kg(m, f"{where} {refs[0]} mass") if m else None,
                          cost=Dist.parse(float(c)) if c else None, lead_d=lead,
                          basis=str(imp.get("basis", "estimated")), source=str(imp.get("source", "") or ""),
                          note=f"{len(refs)} x {value}"))
        lines.append(Line(str(parent), pn, float(len(refs)), refs))
    return parts, lines


def read_kicad_csv(path: Path, range_delim: str = "-") -> list[dict]:
    text = path.read_text(encoding="utf-8-sig")
    reader = csv.DictReader(text.splitlines())
    hdr = {h.lower(): h for h in reader.fieldnames or []}
    need = ("refs", "value", "footprint")
    if not all(k in hdr for k in need):
        raise SchemaError(f"{path}: a KiCad BOM CSV needs the columns Refs, Value, Footprint "
                          f"(kicad-cli sch export bom defaults); found {reader.fieldnames}")
    std = {"refs", "value", "footprint", "qty", "dnp"}
    rows = []
    for r in reader:
        refs = expand_refs(r[hdr["refs"]], range_delim)
        qty = r.get(hdr.get("qty", ""), "")
        if qty and int(float(qty)) != len(refs):
            raise SchemaError(f"{path}: row {r[hdr['refs']]}: Qty {qty} but {len(refs)} references")
        dnp = str(r.get(hdr.get("dnp", ""), "") or "").strip().lower() in ("dnp", "yes", "true", "1", "x")
        rows.append({"refs": refs, "value": r[hdr["value"]], "footprint": r[hdr["footprint"]],
                     "fields": {h: v for h, v in r.items() if h.lower() not in std and v not in (None, "")},
                     "dnp": dnp})
    return rows


def read_kicad_xml(path: Path) -> list[dict]:
    root = ET.parse(path).getroot()
    comps = root.find("components")
    if root.tag != "export" or comps is None:
        raise SchemaError(f"{path}: not a KiCad intermediate netlist (export/components)")
    rows = []
    for c in comps.findall("comp"):
        fields = {f.get("name"): (f.text or "") for f in c.findall("fields/field")}
        props = {p.get("name"): p.get("value", "") for p in c.findall("property")}
        dnp = "dnp" in {k.lower() for k in props} or props.get("exclude_from_bom") is not None
        rows.append({"refs": [c.get("ref")], "value": c.findtext("value", ""),
                     "footprint": c.findtext("footprint", ""), "fields": fields, "dnp": dnp})
    return rows


HARNESS_SCHEMA = "c2o.mfg.harness/1"


def harness_parts(path: Path, imp: dict, where: str, eosat1_root=None):
    """Wire list -> parts and lines under ``parent``."""
    from .bom import Line, Part, parse_part
    from .quantities import mass_kg, units
    doc = load(path, HARNESS_SCHEMA, {"prefix", "wire_types", "wires", "connectors", "contacts",
                                      "service_loop", "source", "currency", "design_reference"}, eosat1_root)
    parent = imp.get("parent")
    if not parent:
        raise SchemaError(f"{where}: give parent (the PN of the harness assembly)")
    loop = float(doc.get("service_loop", 0.0))
    types = doc.get("wire_types") or {}
    length: dict[str, float] = {}
    for i, w in enumerate(doc.get("wires") or []):
        ww = f"{path.name}: wires[{i}]"
        check_keys(w, {"id", "type", "from", "to", "length", "note"}, ww, ("id", "type", "length"))
        if w["type"] not in types:
            raise SchemaError(f"{ww}: wire type {w['type']!r} not in wire_types")
        length[w["type"]] = length.get(w["type"], 0.0) + units.parse(w["length"], "length")
    parts, lines = [], []
    for t, L in length.items():
        spec = types[t]
        wt = f"{path.name}: wire_types.{t}"
        check_keys(spec, {"pn", "name", "mass_per_m", "cost_per_m", "lead", "supplier", "source"}, wt,
                   ("pn", "mass_per_m"))
        tot = L * (1 + loop)
        mpm = mass_kg(spec["mass_per_m"], f"{wt}.mass_per_m")
        p = parse_part({"pn": spec["pn"], "name": spec.get("name", t), "kind": "material", "uom": "m",
                        "supplier": spec.get("supplier", ""), "lead": spec.get("lead"),
                        "cost": spec.get("cost_per_m"), "source": spec.get("source", doc.get("source", "")),
                        "mass": f"{mpm} kg"}, wt)
        parts.append(p)
        lines.append(Line(str(parent), p.pn, tot, note=f"{L:.3f} m + {100*loop:g} % service loop"))
    for key in ("connectors", "contacts"):
        counts: dict[str, int] = {}
        defs: dict[str, dict] = {}
        for i, c in enumerate(doc.get(key) or []):
            cw = f"{path.name}: {key}[{i}]"
            check_keys(c, {"ref", "pn", "name", "qty", "mass", "cost", "lead", "supplier", "source"}, cw, ("pn",))
            counts[c["pn"]] = counts.get(c["pn"], 0) + int(c.get("qty", 1))
            if c["pn"] not in defs or len(c) > len(defs[c["pn"]]):
                defs[c["pn"]] = c
        for pn, n in counts.items():
            c = defs[pn]
            p = parse_part({k: v for k, v in {"pn": pn, "name": c.get("name", pn), "kind": "buy",
                                              "mass": c.get("mass"), "cost": c.get("cost"), "lead": c.get("lead"),
                                              "supplier": c.get("supplier", ""),
                                              "source": c.get("source", doc.get("source", ""))}.items()
                            if v is not None}, f"{path.name}: {key}.{pn}")
            parts.append(p)
            lines.append(Line(str(parent), pn, float(n)))
    return parts, lines, _harness_reference(doc, parts, lines, path)


def _harness_reference(doc: dict, parts, lines, path: Path) -> list:
    """A finding that sets the wire-list mass beside a design figure from another description of
    the same harness (``design_reference: {mass, source, scope}``). It never fails a BOM: the two
    may differ in scope, and the finding says by how much and why."""
    from .bom import Finding
    from .quantities import mass_kg
    ref = doc.get("design_reference")
    if ref is None:
        return []
    where = f"{path.name}: design_reference"
    check_keys(ref, {"mass", "source", "scope"}, where, ("mass",))
    unit = {p.pn: p.mass_kg or 0.0 for p in parts}
    total = sum(unit[ln.pn] * ln.qty for ln in lines)
    ref_kg = mass_kg(ref["mass"], f"{where}.mass")
    text = (f"wire list {1e3 * total:.1f} g against the design reference {1e3 * ref_kg:.1f} g "
            f"({1e3 * (total - ref_kg):+.1f} g); reference: {ref.get('source', 'not stated')}")
    if ref.get("scope"):
        text += "; scope: " + " ".join(str(ref["scope"]).split())
    return [Finding("warning", "harness-reference", text)]


def run_import(imp: dict, base: Path, where: str, eosat1_root=None):
    from .bom import Line, load_parts
    check_keys(imp, IMPORT_KEYS, where)
    srcs = [k for k in ("kicad_csv", "kicad_xml", "harness", "parts") if k in imp]
    if len(srcs) != 1:
        raise SchemaError(f"{where}: give exactly one of kicad_csv, kicad_xml, harness, parts")
    kind = srcs[0]
    p = (base / imp[kind]).resolve()
    if kind == "kicad_csv":
        parts, lines = _group_rows(read_kicad_csv(p), imp, where)
    elif kind == "kicad_xml":
        parts, lines = _group_rows(read_kicad_xml(p), imp, where)
    elif kind == "harness":
        parts, lines, finds = harness_parts(p, imp, where, eosat1_root)
        return parts, lines, finds
    else:
        parts, _ = load_parts(p, eosat1_root)
        lines = []
        if imp.get("parent"):
            q = imp.get("qty") or {}
            lines = [Line(str(imp["parent"]), x.pn, float(q.get(x.pn, 1))) for x in parts]
    return parts, lines, []
