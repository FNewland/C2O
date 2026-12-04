"""TM/TC dictionaries: one model, three readers, a diff and an F Prime exporter.

Readers (all read data only; nothing from ``sim/`` is imported):

* :func:`load_eosat1` - the EOSAT-1 configuration through ``c2o_core.eosat1``:
  ``commands/tc_catalog.yaml`` (mnemonic, service, subtype, S8 function id,
  fields), ``telemetry/parameters.yaml`` (name, id, units; the type is taken from
  the first housekeeping structure in ``telemetry/hk_structures.yaml`` that packs
  the parameter), ``telemetry/hk_structures.yaml`` (SIDs) and
  ``events/event_catalog.yaml`` (name, id, severity).
* :func:`load_xtce` - an XTCE 1.2 file (``xtce/eosat1.xml``): MetaCommands and
  their arguments (types resolved through the ArgumentTypeSet of the enclosing
  SpaceSystem), Parameters, and the HK containers (restriction on ``hk_SID``).
* :func:`load_fprime` - an F Prime JSON dictionary (FPP JSON dictionary
  specification, F Prime v3.4 and later): ``commands``, ``telemetryChannels``,
  ``events``, ``parameters``; qualified types resolved through
  ``typeDefinitions`` (enum representation type, alias).

Types are normalised to ``u8 u16 u32 u64 i8 i16 i32 i64 f32 f64 bool var``
(``var`` = variable-length bytes or string) or ``other:<name>``.

:func:`diff` matches the two sides by name (an explicit map first, then a naming
rule), and reports names on one side only, argument differences (count, order,
name, type), id differences and type differences. :func:`to_fprime` writes an
EOSAT-1 dictionary in F Prime JSON form; the round trip ``diff(d, load_fprime(
to_fprime(d)))`` is empty, which is the tool's own check of both directions.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping

from ._core import eosat1

XTCE_NS = "{http://www.omg.org/spec/XTCE/20180204}"
NORMAL_TYPES = ("u8", "u16", "u32", "u64", "i8", "i16", "i32", "i64", "f32", "f64", "bool", "var")
_EOSAT_TYPES = {"uint8": "u8", "uint16": "u16", "uint32": "u32", "uint64": "u64", "int8": "i8",
                "int16": "i16", "int32": "i32", "int64": "i64", "float32": "f32", "float64": "f64",
                "bool": "bool", "bytes": "var", "string": "var"}
_PACK_TYPES = {"B": "u8", "b": "i8", "H": "u16", "h": "i16", "I": "u32", "i": "i32", "L": "u32",
               "l": "i32", "Q": "u64", "q": "i64", "f": "f32", "d": "f64", "?": "bool"}
FPRIME_TYPE = {"u8": ("U8", "integer", 8, False), "u16": ("U16", "integer", 16, False),
               "u32": ("U32", "integer", 32, False), "u64": ("U64", "integer", 64, False),
               "i8": ("I8", "integer", 8, True), "i16": ("I16", "integer", 16, True),
               "i32": ("I32", "integer", 32, True), "i64": ("I64", "integer", 64, True),
               "f32": ("F32", "float", 32, None), "f64": ("F64", "float", 64, None),
               "bool": ("bool", "bool", None, None), "var": ("string", "string", None, None)}
# EOSAT-1 event severity -> F Prime event severity, used only by to_fprime.
# [ASSUMPTION: a C2O choice; F Prime FATAL is reserved for faults that stop the software.]
SEVERITY_TO_FPRIME = {"INFO": "ACTIVITY_LO", "LOW": "ACTIVITY_HI", "MEDIUM": "WARNING_LO",
                      "HIGH": "WARNING_HI"}


class DictionaryError(ValueError):
    pass


# ------------------------------------------------------------------ model
@dataclass
class Arg:
    name: str
    type: str


@dataclass
class Command:
    name: str
    args: list[Arg] = field(default_factory=list)
    service: int | None = None
    subtype: int | None = None
    func_id: int | None = None
    opcode: int | None = None
    criticality: str | None = None
    description: str = ""


@dataclass
class Channel:
    name: str
    id: int | None = None
    type: str | None = None
    units: str = ""
    subsystem: str = ""


@dataclass
class Event:
    name: str
    id: int | None = None
    severity: str | None = None


@dataclass
class Dictionary:
    name: str
    kind: str                                   # eosat1 | xtce | fprime
    source: str = ""
    commands: dict[str, Command] = field(default_factory=dict)
    telemetry: dict[str, Channel] = field(default_factory=dict)
    events: dict[str, Event] = field(default_factory=dict)
    parameters: dict[str, Channel] = field(default_factory=dict)   # F Prime parameters
    hk_sids: list[int] = field(default_factory=list)                # EOSAT-1 SIDs or XTCE HK containers
    meta: dict[str, Any] = field(default_factory=dict)

    def counts(self) -> dict[str, int]:
        return {"commands": len(self.commands), "telemetry": len(self.telemetry),
                "events": len(self.events), "parameters": len(self.parameters),
                "hk_sids": len(self.hk_sids)}


def _int(v) -> int | None:
    if v is None:
        return None
    if isinstance(v, int):
        return v
    s = str(v).strip()
    return int(s, 0)


# ------------------------------------------------------------------ EOSAT-1
def load_eosat1(root: str | Path | None = None) -> Dictionary:
    cfg = eosat1.load(root, numbers=None) if root else eosat1.load(numbers=None)
    d = Dictionary("EOSAT-1", "eosat1", str(cfg.root))
    for c in cfg.raw("commands/tc_catalog.yaml")["commands"]:
        args = [Arg(f["name"], _EOSAT_TYPES.get(str(f["type"]), f"other:{f['type']}"))
                for f in c.get("fields", []) or []]
        if c["name"] in d.commands:
            raise DictionaryError(f"duplicate command {c['name']} in tc_catalog.yaml")
        d.commands[c["name"]] = Command(c["name"], args, int(c["service"]), int(c["subtype"]),
                                        _int(c.get("func_id")), None, c.get("criticality"),
                                        str(c.get("description", "")))
    hk = cfg.raw("telemetry/hk_structures.yaml")["structures"]
    ptype: dict[int, str] = {}
    for s in hk:
        for p in s["parameters"]:
            ptype.setdefault(_int(p["param_id"]), _PACK_TYPES.get(p["pack_format"], f"other:{p['pack_format']}"))
    d.hk_sids = sorted(int(s["sid"]) for s in hk)
    tm = cfg.raw("telemetry/parameters.yaml")
    for p in (tm["parameters"] if isinstance(tm, dict) else tm):
        pid = _int(p["id"])
        d.telemetry[p["name"]] = Channel(p["name"], pid, ptype.get(pid), str(p.get("units", "") or ""),
                                         str(p.get("subsystem", "")))
    for e in cfg.raw("events/event_catalog.yaml")["events"]:
        d.events[e["name"]] = Event(e["name"], _int(e["id"]), str(e.get("severity")))
    d.meta = {f: cfg.get(f"{f}:{k}").source.blob_sha
              for f, k in (("commands/tc_catalog.yaml", "commands"), ("telemetry/parameters.yaml", "parameters"),
                           ("telemetry/hk_structures.yaml", "structures"), ("events/event_catalog.yaml", "events"))}
    return d


# ------------------------------------------------------------------ XTCE
def _xtce_type(el: ET.Element) -> str:
    tag = el.tag.replace(XTCE_NS, "")
    if tag.startswith("Float"):
        enc = el.find(f"{XTCE_NS}FloatDataEncoding")
        bits = int((enc.get("sizeInBits") if enc is not None else None) or el.get("sizeInBits") or 32)
        return "f64" if bits == 64 else "f32"
    if tag.startswith("Boolean"):
        return "bool"
    if tag.startswith("Binary") or tag.startswith("String"):
        return "var"
    enc = el.find(f"{XTCE_NS}IntegerDataEncoding")
    if enc is not None:
        bits = int(enc.get("sizeInBits", 32))
        signed = enc.get("encoding", "unsigned") != "unsigned"
        return f"{'i' if signed else 'u'}{bits}"
    return f"other:{tag}"


def load_xtce(path: str | Path) -> Dictionary:
    path = Path(path)
    root = ET.parse(path).getroot()
    d = Dictionary(root.get("name", path.stem), "xtce", str(path))
    global_types: dict[str, str] = {}
    for ts in root.iter(f"{XTCE_NS}ArgumentTypeSet"):
        for el in ts:
            global_types.setdefault(el.get("name"), _xtce_type(el))

    def walk(ss: ET.Element, inherited: dict[str, str]):
        local = dict(inherited)
        cmd_md = ss.find(f"{XTCE_NS}CommandMetaData")
        if cmd_md is not None:
            ats = cmd_md.find(f"{XTCE_NS}ArgumentTypeSet")
            if ats is not None:
                for el in ats:
                    local[el.get("name")] = _xtce_type(el)
            mcs = cmd_md.find(f"{XTCE_NS}MetaCommandSet")
            for mc in (mcs if mcs is not None else []):
                if mc.tag != f"{XTCE_NS}MetaCommand":
                    continue
                args = []
                for a in mc.iter(f"{XTCE_NS}Argument"):
                    ref = a.get("argumentTypeRef")
                    args.append(Arg(a.get("name"), local.get(ref) or global_types.get(ref) or f"other:{ref}"))
                name = mc.get("name")
                func = None
                for fx in mc.iter(f"{XTCE_NS}FixedValueEntry"):
                    if fx.get("name") == "func_id":
                        func = int(fx.get("binaryValue"), 16)
                d.commands[name] = Command(name, args, func_id=func)
        for sub in ss.findall(f"{XTCE_NS}SpaceSystem"):
            walk(sub, local)

    walk(root, {})
    for p in root.iter(f"{XTCE_NS}Parameter"):
        d.telemetry[p.get("name")] = Channel(p.get("name"))
    sids = []
    for c in root.iter(f"{XTCE_NS}SequenceContainer"):
        for cmp_ in c.iter(f"{XTCE_NS}Comparison"):
            if str(cmp_.get("parameterRef", "")).endswith("hk_SID"):
                sids.append(int(cmp_.get("value")))
    d.hk_sids = sorted(sids)
    return d


# ------------------------------------------------------------------ F Prime JSON
def _loads_lenient(text: str) -> Any:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # the specification's own examples carry trailing commas
        return json.loads(re.sub(r",(\s*[}\]])", r"\1", text))


def _fprime_type(t: Mapping, typedefs: Mapping[str, Mapping]) -> str:
    kind = t.get("kind")
    name = t.get("name", "")
    if kind == "integer":
        return f"{'i' if t.get('signed') else 'u'}{int(t.get('size', 32))}"
    if kind == "float":
        return "f64" if int(t.get("size", 32)) == 64 else "f32"
    if kind == "bool":
        return "bool"
    if kind == "string":
        return "var"
    if kind == "qualifiedIdentifier":
        td = typedefs.get(name)
        if td is None:
            return f"other:{name}"
        if td.get("kind") == "enum" and "representationType" in td:
            return _fprime_type(td["representationType"], typedefs)
        if td.get("kind") == "alias" and "underlyingType" in td:
            return _fprime_type(td["underlyingType"], typedefs)
        return f"other:{name}"
    return f"other:{name or kind}"


def load_fprime(path: str | Path) -> Dictionary:
    path = Path(path)
    doc = _loads_lenient(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or "commands" not in doc:
        raise DictionaryError(f"{path}: not an F Prime JSON dictionary (no 'commands')")
    md = doc.get("metadata", {}) or {}
    d = Dictionary(str(md.get("deploymentName", path.stem)), "fprime", str(path), meta=dict(md))
    typedefs = {t.get("qualifiedName", t.get("name")): t for t in doc.get("typeDefinitions", []) or []}
    for c in doc.get("commands", []) or []:
        args = [Arg(p["name"], _fprime_type(p.get("type", {}), typedefs)) for p in c.get("formalParams", []) or []]
        d.commands[c["name"]] = Command(c["name"], args, opcode=_int(c.get("opcode")),
                                        description=str(c.get("annotation", "") or ""))
    for ch in doc.get("telemetryChannels", []) or []:
        d.telemetry[ch["name"]] = Channel(ch["name"], _int(ch.get("id")), _fprime_type(ch.get("type", {}), typedefs))
    for e in doc.get("events", []) or []:
        d.events[e["name"]] = Event(e["name"], _int(e.get("id")), e.get("severity"))
    for p in doc.get("parameters", []) or []:
        d.parameters[p["name"]] = Channel(p["name"], _int(p.get("id")), _fprime_type(p.get("type", {}), typedefs))
    return d


def load(kind: str, path: str | Path | None = None) -> Dictionary:
    if kind == "eosat1":
        return load_eosat1(path)
    if kind == "xtce":
        if path is None:
            path = eosat1.default_root() / "xtce" / "eosat1.xml"
        return load_xtce(path)
    if kind == "fprime":
        if path is None:
            raise DictionaryError("an F Prime dictionary needs a path")
        return load_fprime(path)
    raise DictionaryError(f"unknown dictionary kind {kind!r} (eosat1, xtce, fprime)")


# ------------------------------------------------------------------ export to F Prime JSON
def to_fprime(d: Dictionary, deployment: str = "EOSAT1", spec_version: str = "1.0.0") -> dict:
    """An F Prime JSON dictionary (spec v1.0) holding ``d``'s commands, channels and
    events. Component instance = ``pus<service>`` for commands and the subsystem for
    channels. Opcodes ``0x1000 * service + n`` (n counts within the service);
    channel and event ids are the EOSAT-1 ids. Types: :data:`FPRIME_TYPE`."""
    def tdesc(t: str | None) -> dict:
        n, kind, size, signed = FPRIME_TYPE.get(t or "f32", ("F32", "float", 32, None))
        out = {"name": n, "kind": kind}
        if size is not None:
            out["size"] = size
        if signed is not None:
            out["signed"] = signed
        return out
    per_service: dict[int, int] = {}
    cmds = []
    for c in d.commands.values():
        s = c.service or 0
        per_service[s] = per_service.get(s, 0) + 1
        ann = f"TC[{c.service},{c.subtype}]" + (f" function {c.func_id}" if c.func_id is not None else "")
        cmds.append({"name": f"{deployment}.pus{s}.{c.name}", "commandKind": "sync",
                     "opcode": 0x1000 * s + per_service[s],
                     "formalParams": [{"name": a.name, "type": tdesc(a.type), "ref": False} for a in c.args],
                     "annotation": ann})
    chans = [{"name": f"{deployment}.{ch.subsystem or 'tm'}.{ch.name.replace('.', '_')}",
              "type": tdesc(ch.type), "id": ch.id, "telemetryUpdate": "always",
              "annotation": (f"units {ch.units}" if ch.units else "")
              + ("" if ch.type else " (type not packed in any HK structure; F32 assumed)")}
             for ch in d.telemetry.values()]
    evs = [{"name": f"{deployment}.events.{e.name}",
            "severity": SEVERITY_TO_FPRIME.get(str(e.severity), "ACTIVITY_LO"),
            "formalParams": [], "id": e.id, "format": e.name}
           for e in d.events.values()]
    return {"metadata": {"deploymentName": deployment, "frameworkVersion": "none (exported by c2o_fsw_kit)",
                         "projectVersion": "EOSAT-1", "libraryVersions": [],
                         "dictionarySpecVersion": spec_version},
            "typeDefinitions": [], "constants": [], "commands": cmds, "parameters": [],
            "events": evs, "telemetryChannels": chans, "records": [], "containers": [],
            "telemetryPacketSets": []}


# ------------------------------------------------------------------ diff
RULES = ("exact", "xtce", "fprime")


def _key(name: str, kind: str, section: str, rule: str) -> str:
    if rule == "exact":
        return name
    if rule == "xtce":
        return name.replace(".", "_") if section == "telemetry" else name
    if rule == "fprime":
        if kind == "fprime":
            return name.rsplit(".", 1)[-1].lower()
        return name.replace(".", "_").lower()
    raise DictionaryError(f"unknown naming rule {rule!r} {RULES}")


def default_rule(a: Dictionary, b: Dictionary) -> str:
    kinds = {a.kind, b.kind}
    if "fprime" in kinds:
        return "fprime"
    if kinds == {"eosat1", "xtce"}:
        return "xtce"
    return "exact"


@dataclass
class SectionDiff:
    section: str
    n_a: int
    n_b: int
    matched: list[tuple[str, str]] = field(default_factory=list)
    only_a: list[str] = field(default_factory=list)
    only_b: list[str] = field(default_factory=list)
    mismatches: list[dict] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        return not (self.only_a or self.only_b or self.mismatches)

    def as_dict(self) -> dict:
        return {"section": self.section, "n_a": self.n_a, "n_b": self.n_b, "matched": len(self.matched),
                "only_a": self.only_a, "only_b": self.only_b, "mismatches": self.mismatches}


@dataclass
class DictDiff:
    a: str
    b: str
    rule: str
    sections: dict[str, SectionDiff]
    hk: dict | None = None

    @property
    def clean(self) -> bool:
        return all(s.clean for s in self.sections.values()) and not (self.hk and self.hk["without_container"])

    def as_dict(self) -> dict:
        out = {"a": self.a, "b": self.b, "rule": self.rule,
               "sections": {k: v.as_dict() for k, v in self.sections.items()}}
        if self.hk is not None:
            out["hk"] = self.hk
        return out


def _cmp_args(ca: Command, cb: Command, compare_names: bool) -> list[str]:
    out = []
    if len(ca.args) != len(cb.args):
        out.append(f"argument count {len(ca.args)} vs {len(cb.args)}")
    for i, (x, y) in enumerate(zip(ca.args, cb.args)):
        if compare_names and x.name != y.name:
            out.append(f"argument {i + 1} name {x.name} vs {y.name}")
        if x.type != y.type:
            out.append(f"argument {i + 1} ({x.name}) type {x.type} vs {y.type}")
    return out


def diff(a: Dictionary, b: Dictionary, mapping: Mapping[str, Mapping[str, str]] | None = None,
         rule: str | None = None, sections: Iterable[str] = ("commands", "telemetry", "events"),
         scope: Mapping[str, Any] | None = None, compare_ids: bool = False,
         compare_types: bool = True, compare_arg_names: bool = True) -> DictDiff:
    """Compare two dictionaries section by section.

    ``mapping``: ``{"commands": {name_a: name_b}, "telemetry": {...}, "events": {...}}``
    applied before the naming ``rule`` (default from the two kinds). ``scope``
    restricts side A: ``{"mapped": True}`` keeps only mapped names; ``{"services":
    [8, 17]}`` keeps those PUS services. ``compare_ids`` compares channel and
    event ids (EOSAT-1 ids against F Prime ids); ``compare_types`` compares
    argument types and, when both sides know them, channel types.
    """
    rule = rule or default_rule(a, b)
    mapping = mapping or {}
    scope = scope or {}
    out: dict[str, SectionDiff] = {}
    for sec in sections:
        A: dict = getattr(a, sec)
        B: dict = getattr(b, sec)
        mp = dict(mapping.get(sec, {}) or {})
        names_a = list(A)
        if scope.get("mapped"):
            names_a = [n for n in names_a if n in mp]
        if sec == "commands" and scope.get("services"):
            svc = {int(s) for s in scope["services"]}
            names_a = [n for n in names_a if A[n].service in svc]
        bkeys: dict[str, str] = {}
        for nb in B:
            bkeys.setdefault(_key(nb, b.kind, sec, rule), nb)
        sd = SectionDiff(sec, len(names_a), len(B))
        used_b = set()
        for na in names_a:
            nb = mp.get(na)
            if nb is not None and nb not in B:
                sd.mismatches.append({"a": na, "b": nb, "what": "mapped name not in B"})
                continue
            if nb is None:
                nb = bkeys.get(_key(na, a.kind, sec, rule))
            if nb is None or nb in used_b:
                sd.only_a.append(na)
                continue
            used_b.add(nb)
            sd.matched.append((na, nb))
            xa, xb = A[na], B[nb]
            if sec == "commands" and compare_types:
                for m in _cmp_args(xa, xb, compare_arg_names):
                    sd.mismatches.append({"a": na, "b": nb, "what": m})
            if sec == "telemetry" and compare_types and xa.type and xb.type and xa.type != xb.type:
                sd.mismatches.append({"a": na, "b": nb, "what": f"type {xa.type} vs {xb.type}"})
            if sec in ("telemetry", "events") and compare_ids and xa.id is not None and xb.id is not None \
                    and xa.id != xb.id:
                sd.mismatches.append({"a": na, "b": nb, "what": f"id 0x{xa.id:04X} vs 0x{xb.id:04X}"})
        if not scope.get("mapped") and not scope.get("services"):
            sd.only_b = [nb for nb in B if nb not in used_b]
        else:
            sd.only_b = []
        out[sec] = sd
    hk = None
    if a.kind == "eosat1" and b.kind == "xtce":
        hk = {"sids": a.hk_sids, "containers": b.hk_sids,
              "without_container": sorted(set(a.hk_sids) - set(b.hk_sids)),
              "container_without_sid": sorted(set(b.hk_sids) - set(a.hk_sids))}
    return DictDiff(a.name, b.name, rule, out, hk)


def write_fprime(d: Dictionary, path: str | Path, deployment: str = "EOSAT1") -> Path:
    path = Path(path)
    path.write_text(json.dumps(to_fprime(d, deployment), indent=1), encoding="utf-8")
    return path
