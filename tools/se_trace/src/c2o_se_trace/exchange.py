"""Exchange formats: ReqIF 1.2, StrictDoc ``.sdoc``, CSV, and import of SpaceCDF's RTM export.

ReqIF
-----
Written and read with the standard library (``xml.etree``), in the layout SpaceCDF's exporter
uses (``design/packages/spacecdf-agents/.../exporters/reqif/adapter.py``): one SPEC-OBJECT-TYPE
"SpaceCDF Requirement" whose STRING attributes are named ``SCDF-ATTR-<NAME>`` (code, text,
rationale, level, verification_method, verification_phase, status, threshold_param_path,
threshold_op, threshold_value, ...), the first parent in the SPEC-HIERARCHY and further parents
as ``derives`` SPEC-RELATIONs, so SpaceCDF's ``/import/reqif`` reads the file. One extra
attribute, ``se_trace_record``, carries the whole record as JSON so that a round trip through
this tool loses nothing; SpaceCDF ignores it. Namespace and element names follow OMG ReqIF 1.2
(formal/16-07-01); the tests validate the output against the OMG schema when one is installed.

StrictDoc
---------
``.sdoc`` with a ``[GRAMMAR]`` block declaring the se_trace fields, parents as
``RELATIONS: - TYPE: Parent``. StrictDoc 0.32.4 (Apache-2.0) parses it; it is not needed to
write it.
"""
from __future__ import annotations

import csv
import io
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from . import __version__
from .model import (LEVEL_ALIASES, LEVELS, Requirement, SchemaError, VcdLine, norm_methods,
                    norm_stage, parse_requirement)

NS = "http://www.omg.org/spec/ReqIF/20110401/reqif.xsd"
SPEC_OBJECT_TYPE_ID = "SCDF-TYPE-REQUIREMENT"
SPECIFICATION_TYPE_ID = "SCDF-TYPE-SPECIFICATION"
SPECIFICATION_ID = "SCDF-SPEC-REQUIREMENTS"
DATATYPE_STRING_ID = "SCDF-DT-STRING"
#: SpaceCDF attribute names (adapter.py ATTRIBUTES, first block) used by this tool, plus the record
ATTRIBUTES = ("code", "text", "rationale", "level", "verification_method", "verification_phase",
              "status", "threshold_param_path", "threshold_op", "threshold_value", "threshold_unit",
              "req_type", "responsible_position", "verification_level", "verification_methods",
              "open_item", "open_item_note", "acceptance", "verification_model", "se_trace_record")
RELATION_KINDS = ("derives",)


def _attr_id(name: str) -> str:
    return f"SCDF-ATTR-{name.upper()}"


def _now(fixed: str | None = None) -> str:
    return fixed or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _values(r: Requirement) -> dict[str, str]:
    t = r.config[0] if r.config else None
    thr_unit = ""
    if t is not None and isinstance(t.threshold, str):
        m = re.match(r"^\s*[-+]?[\d.eE+-]+\s*(\S.*)$", t.threshold)
        thr_unit = m.group(1) if m else ""
    return {
        "code": r.id, "text": r.text, "rationale": r.rationale, "level": r.level,
        "verification_method": r.method[0] if r.method else "", "verification_phase": r.closes_at,
        "status": r.status, "threshold_param_path": (t.key or ",".join(t.keys) or t.number) if t else "",
        "threshold_op": t.compare if t else "", "threshold_value": json.dumps(t.threshold) if t and t.threshold is not None else "",
        "threshold_unit": thr_unit, "req_type": r.type, "responsible_position": r.owner,
        "verification_level": r.verification_level, "verification_methods": ",".join(r.method),
        "open_item": ("true" if r.tbx else "false"),
        "open_item_note": json.dumps([t.__dict__ for t in r.tbx]) if r.tbx else "",
        "acceptance": r.acceptance, "verification_model": r.verification_model,
        "se_trace_record": json.dumps(r.as_record(), ensure_ascii=False, sort_keys=True),
    }


def to_reqif(reqs: list[Requirement], title: str = "se_trace requirements", when: str | None = None) -> str:
    """ReqIF 1.2 XML text (UTF-8) of the requirement set."""
    ts = _now(when)
    ET.register_namespace("", NS)
    q = lambda tag: f"{{{NS}}}{tag}"  # noqa: E731
    root = ET.Element(q("REQ-IF"))
    hdr = ET.SubElement(ET.SubElement(root, q("THE-HEADER")), q("REQ-IF-HEADER"), IDENTIFIER="C2O-SE-TRACE-HEADER")
    for tag, text in (("CREATION-TIME", ts), ("REQ-IF-TOOL-ID", "c2o-se_trace"), ("REQ-IF-VERSION", "1.0"),
                      ("SOURCE-TOOL-ID", f"c2o-se_trace {__version__}"), ("TITLE", title)):
        ET.SubElement(hdr, q(tag)).text = text
    content = ET.SubElement(ET.SubElement(root, q("CORE-CONTENT")), q("REQ-IF-CONTENT"))
    dts = ET.SubElement(content, q("DATATYPES"))
    ET.SubElement(dts, q("DATATYPE-DEFINITION-STRING"), {"IDENTIFIER": DATATYPE_STRING_ID, "LAST-CHANGE": ts,
                                                         "LONG-NAME": "String", "MAX-LENGTH": "65535"})
    types = ET.SubElement(content, q("SPEC-TYPES"))
    sot = ET.SubElement(types, q("SPEC-OBJECT-TYPE"), {"IDENTIFIER": SPEC_OBJECT_TYPE_ID, "LAST-CHANGE": ts,
                                                       "LONG-NAME": "SpaceCDF Requirement"})
    attrs = ET.SubElement(sot, q("SPEC-ATTRIBUTES"))
    for a in ATTRIBUTES:
        ad = ET.SubElement(attrs, q("ATTRIBUTE-DEFINITION-STRING"),
                           {"IDENTIFIER": _attr_id(a), "LAST-CHANGE": ts, "LONG-NAME": a})
        ET.SubElement(ET.SubElement(ad, q("TYPE")), q("DATATYPE-DEFINITION-STRING-REF")).text = DATATYPE_STRING_ID
    ET.SubElement(types, q("SPECIFICATION-TYPE"), {"IDENTIFIER": SPECIFICATION_TYPE_ID, "LAST-CHANGE": ts,
                                                   "LONG-NAME": "SpaceCDF Specification"})
    for k in RELATION_KINDS:
        ET.SubElement(types, q("SPEC-RELATION-TYPE"), {"IDENTIFIER": f"SCDF-REL-{k.upper()}", "LAST-CHANGE": ts,
                                                       "LONG-NAME": k})
    objs = ET.SubElement(content, q("SPEC-OBJECTS"))
    for r in reqs:
        so = ET.SubElement(objs, q("SPEC-OBJECT"), {"IDENTIFIER": r.id, "LAST-CHANGE": ts, "LONG-NAME": r.id})
        vals = ET.SubElement(so, q("VALUES"))
        for a, v in _values(r).items():
            av = ET.SubElement(vals, q("ATTRIBUTE-VALUE-STRING"), {"THE-VALUE": v})
            ET.SubElement(ET.SubElement(av, q("DEFINITION")), q("ATTRIBUTE-DEFINITION-STRING-REF")).text = _attr_id(a)
        ET.SubElement(ET.SubElement(so, q("TYPE")), q("SPEC-OBJECT-TYPE-REF")).text = SPEC_OBJECT_TYPE_ID
    ids = {r.id for r in reqs}
    rels = ET.SubElement(content, q("SPEC-RELATIONS"))
    for r in reqs:
        for p in [p for p in r.parent if p in ids][1:]:
            sr = ET.SubElement(rels, q("SPEC-RELATION"), {"IDENTIFIER": f"SCDF-RELATION-{r.id}-{p}", "LAST-CHANGE": ts})
            ET.SubElement(ET.SubElement(sr, q("SOURCE")), q("SPEC-OBJECT-REF")).text = r.id
            ET.SubElement(ET.SubElement(sr, q("TARGET")), q("SPEC-OBJECT-REF")).text = p
            ET.SubElement(ET.SubElement(sr, q("TYPE")), q("SPEC-RELATION-TYPE-REF")).text = "SCDF-REL-DERIVES"
    specs = ET.SubElement(content, q("SPECIFICATIONS"))
    spec = ET.SubElement(specs, q("SPECIFICATION"), {"IDENTIFIER": SPECIFICATION_ID, "LAST-CHANGE": ts,
                                                     "LONG-NAME": title})
    ET.SubElement(ET.SubElement(spec, q("TYPE")), q("SPECIFICATION-TYPE-REF")).text = SPECIFICATION_TYPE_ID
    kids: dict[str | None, list[Requirement]] = {}
    for r in reqs:
        first = next((p for p in r.parent if p in ids), None)
        kids.setdefault(first, []).append(r)

    def node(parent_el, r: Requirement):
        h = ET.SubElement(parent_el, q("SPEC-HIERARCHY"), {"IDENTIFIER": f"SCDF-HIER-{r.id}", "LAST-CHANGE": ts})
        ET.SubElement(ET.SubElement(h, q("OBJECT")), q("SPEC-OBJECT-REF")).text = r.id
        if kids.get(r.id):
            ch = ET.SubElement(h, q("CHILDREN"))
            for c in kids[r.id]:
                node(ch, c)

    top = kids.get(None, [])
    if top:
        ch = ET.SubElement(spec, q("CHILDREN"))
        for r in top:
            node(ch, r)
    ET.indent(root, "  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def from_reqif(text: str) -> list[Requirement]:
    """Requirements back from ReqIF: the ``se_trace_record`` when present (lossless), else the
    SpaceCDF attributes with parents from the hierarchy and ``derives`` relations."""
    root = ET.fromstring(text)
    q = lambda tag: f"{{{NS}}}{tag}"  # noqa: E731
    parents: dict[str, list[str]] = {}

    def walk(el, parent):
        for h in el.findall(q("SPEC-HIERARCHY")):
            obj = h.find(f"{q('OBJECT')}/{q('SPEC-OBJECT-REF')}").text
            if parent:
                parents.setdefault(obj, []).append(parent)
            ch = h.find(q("CHILDREN"))
            if ch is not None:
                walk(ch, obj)

    for spec in root.iter(q("SPECIFICATION")):
        ch = spec.find(q("CHILDREN"))
        if ch is not None:
            walk(ch, None)
    for sr in root.iter(q("SPEC-RELATION")):
        s = sr.find(f"{q('SOURCE')}/{q('SPEC-OBJECT-REF')}").text
        t = sr.find(f"{q('TARGET')}/{q('SPEC-OBJECT-REF')}").text
        parents.setdefault(s, []).append(t)
    out = []
    for so in root.iter(q("SPEC-OBJECT")):
        ident = so.get("IDENTIFIER")
        vals = {}
        for av in so.iter(q("ATTRIBUTE-VALUE-STRING")):
            ref = av.find(f"{q('DEFINITION')}/{q('ATTRIBUTE-DEFINITION-STRING-REF')}").text
            vals[ref.replace("SCDF-ATTR-", "").lower()] = av.get("THE-VALUE")
        if vals.get("se_trace_record"):
            rec = json.loads(vals["se_trace_record"])
        else:
            lvl = (vals.get("level") or "system").lower()
            rec = {"id": vals.get("code") or ident, "text": vals.get("text") or "",
                   "level": lvl if lvl in LEVELS or lvl in LEVEL_ALIASES else "system",
                   "rationale": vals.get("rationale") or "", "owner": vals.get("responsible_position") or "",
                   "method": vals.get("verification_methods") or vals.get("verification_method") or [],
                   "closes_at": vals.get("verification_phase") or "", "parent": parents.get(ident, [])}
        out.append(parse_requirement(rec, f"ReqIF SPEC-OBJECT {ident}"))
    return out


# ------------------------------------------------------------------ StrictDoc
SDOC_FIELDS = ("UID", "LEVEL", "STATUS", "TITLE", "STATEMENT", "RATIONALE", "METHOD", "VERIFICATION_LEVEL",
               "CLOSES_AT", "OWNER", "TYPE", "TBX", "TRACE")


def _sdoc_value(v: str) -> str:
    v = str(v).strip()
    if "\n" in v or len(v) > 100:
        return ">>>\n" + v + "\n<<<"
    return v


def to_sdoc(reqs: list[Requirement], title: str = "se_trace requirements") -> str:
    lines = ["[DOCUMENT]", f"TITLE: {title}", "", "[GRAMMAR]", "ELEMENTS:", "- TAG: REQUIREMENT", "  FIELDS:"]
    for f in SDOC_FIELDS:
        lines += [f"  - TITLE: {f}", "    TYPE: String", f"    REQUIRED: {'True' if f in ('UID', 'STATEMENT') else 'False'}"]
    lines += ["  RELATIONS:", "  - TYPE: Parent"]
    ids = {r.id for r in reqs}
    for r in reqs:
        vals = {"UID": r.id, "LEVEL": r.level, "STATUS": r.status, "TITLE": r.title, "STATEMENT": r.text,
                "RATIONALE": r.rationale, "METHOD": ", ".join(r.method), "VERIFICATION_LEVEL": r.verification_level,
                "CLOSES_AT": r.closes_at, "OWNER": r.owner, "TYPE": r.type,
                "TBX": json.dumps([t.__dict__ for t in r.tbx]) if r.tbx else "",
                "TRACE": json.dumps(r.as_record().get("config"), ensure_ascii=False) if r.config else ""}
        lines += ["", "[REQUIREMENT]"]
        for f in SDOC_FIELDS:
            if vals[f]:
                lines.append(f"{f}: {_sdoc_value(vals[f])}")
        ps = [p for p in r.parent if p in ids]
        if ps:
            lines.append("RELATIONS:")
            for p in ps:
                lines += ["- TYPE: Parent", f"  VALUE: {p}"]
    return "\n".join(lines) + "\n"


def from_sdoc(text: str) -> list[Requirement]:
    """Read back the subset of SDoc that :func:`to_sdoc` writes (for the round-trip check)."""
    out = []
    for block in text.split("\n[REQUIREMENT]\n")[1:]:
        fields: dict[str, str] = {}
        parents: list[str] = []
        lines = block.split("\n")
        i = 0
        while i < len(lines):
            ln = lines[i]
            m = re.match(r"^([A-Z_]+): (.*)$", ln)
            if m and m.group(2) == ">>>":
                j = lines.index("<<<", i + 1)
                fields[m.group(1)] = "\n".join(lines[i + 1:j])
                i = j + 1
                continue
            if m:
                fields[m.group(1)] = m.group(2)
            elif ln.startswith("  VALUE: "):
                parents.append(ln[len("  VALUE: "):])
            i += 1
        rec = {"id": fields["UID"], "text": fields["STATEMENT"], "level": fields.get("LEVEL", "system"),
               "parent": parents, "method": [x.strip() for x in fields.get("METHOD", "").split(",") if x.strip()],
               "status": fields.get("STATUS", "draft")}
        for f, k in (("TITLE", "title"), ("RATIONALE", "rationale"), ("VERIFICATION_LEVEL", "verification_level"),
                     ("CLOSES_AT", "closes_at"), ("OWNER", "owner"), ("TYPE", "type")):
            if fields.get(f):
                rec[k] = fields[f]
        if fields.get("TBX"):
            rec["tbx"] = json.loads(fields["TBX"])
        if fields.get("TRACE"):
            rec["config"] = json.loads(fields["TRACE"])
        out.append(parse_requirement(rec, f"sdoc {fields['UID']}"))
    return out


# ------------------------------------------------------------------ CSV
RTM_CSV_COLUMNS = ("id", "level", "text", "parents", "children", "method", "verification_level", "closes_at",
                   "status", "owner", "traces")


def rtm_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(RTM_CSV_COLUMNS)
    for r in rows:
        w.writerow([r["id"], r["level"], r.get("text", ""), "; ".join(r["parents"]), "; ".join(r["children"]),
                    ",".join(r["method"]), r["verification_level"], r["closes_at"], r["status"], r["owner"],
                    "; ".join(x for x in r["traces"] if x)])
    return buf.getvalue()


# ------------------------------------------------------------------ SpaceCDF RTM import
#: SpaceCDF ``routers/analyses_vv.py`` RTM_COLUMNS (export/rtm.csv)
SPACECDF_RTM_COLUMNS = ("requirement_code", "requirement_text", "requirement_level", "method", "verification_level",
                        "phase", "facility", "acceptance_criterion", "status", "evidence_ref", "linked_elements",
                        "linked_functions")
FROM_SPACECDF_STATUS = {"planned": "open", "in_progress": "open", "passed": "closed", "failed": "open-ncr",
                        "waived": "closed-rfw"}


def import_spacecdf_rtm(text: str) -> tuple[list[Requirement], list[VcdLine]]:
    """SpaceCDF ``/export/rtm.csv`` -> requirements and VCD lines (one line per verification item;
    a requirement verified by several items gets every method)."""
    rd = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    if tuple(rd.fieldnames or ()) != SPACECDF_RTM_COLUMNS:
        raise SchemaError(f"not a SpaceCDF RTM export: columns {rd.fieldnames}")
    reqs: dict[str, Requirement] = {}
    lines: list[VcdLine] = []
    for i, row in enumerate(rd):
        w = f"rtm.csv row {i + 2}"
        lvl = (row["requirement_level"] or "system").strip().lower()
        lvl = lvl if lvl in LEVELS or lvl in LEVEL_ALIASES else "system"
        st = FROM_SPACECDF_STATUS.get((row["status"] or "planned").strip(), "open")
        meth = norm_methods(row["method"], w)
        code = row["requirement_code"].strip()
        if code not in reqs:
            reqs[code] = parse_requirement({"id": code, "text": row["requirement_text"] or code, "level": lvl,
                                            "method": meth, "closes_at": row["phase"] or "", "status": st,
                                            "verification_level": row["verification_level"] or "",
                                            "acceptance": row["acceptance_criterion"] or ""}, w)
        else:
            reqs[code].method = sorted(set(reqs[code].method) | set(meth))
        lines.append(VcdLine(id=code, level=reqs[code].level, method=meth,
                             closes_at=norm_stage(row["phase"], w) if row["phase"] else "", status=st,
                             evidence=row["evidence_ref"] or "", text=row["requirement_text"] or "",
                             verification_level=row["verification_level"] or ""))
    return list(reqs.values()), lines


def requirements_yaml(reqs: list[Requirement], spec: str = "IMPORTED") -> str:
    import yaml
    doc = {"schema": "c2o.se_trace.requirements/1", "spec": spec,
           "requirements": [r.as_record() for r in reqs]}
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100)
