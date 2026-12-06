"""Requirement, evidence and VCD records, and their versioned YAML files.

Schemas (TOOL_MAP principle 3: the ``schema:`` line comes first; unknown keys are errors):

* ``c2o.se_trace.requirements/1``  one specification: ``spec``, ``title``, ``requirements: [...]``
* ``c2o.se_trace.evidence/1``      closure evidence: ``evidence: [...]``
* ``c2o.se_trace.vcd/1``           verification lines without requirement text (a VCD sample)

A requirement record (D2 Appendix B.2.1)::

    id, text, type, level, parent, rationale, method, verification_level, closes_at,
    owner, status, tbx, config, acceptance, verification_model, note

``level`` takes the names mission | system | subsystem | interface | operations or the
codes MR/SR/SSR/IR/OR (and M/S/SS/I/O as used in D2 Chapter 13). ``method`` is a list of
A, T, I, R, D. ``status`` is one of :data:`STATUSES`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

REQ_SCHEMA = "c2o.se_trace.requirements/1"
EVIDENCE_SCHEMA = "c2o.se_trace.evidence/1"
VCD_SCHEMA = "c2o.se_trace.vcd/1"

LEVELS = ("mission", "system", "subsystem", "interface", "operations", "unit")
LEVEL_ALIASES = {"mr": "mission", "m": "mission", "sr": "system", "s": "system",
                 "ssr": "subsystem", "ss": "subsystem", "ir": "interface", "i": "interface",
                 "or": "operations", "o": "operations", "u": "unit"}
LEVEL_CODES = {"mission": "MR", "system": "SR", "subsystem": "SSR", "interface": "IR",
               "operations": "OR", "unit": "UR"}
METHODS = ("A", "T", "I", "R", "D")
METHOD_NAMES = {"A": "analysis", "T": "test", "I": "inspection", "R": "review of design",
                "D": "demonstration"}
CLOSED = ("closed", "closed-rfd", "closed-rfw", "closed-ops")
STATUSES = ("draft", "baselined", "open", "open-ncr", "open-iov") + CLOSED
#: review stages in lifecycle order (ECSS-M-ST-10C Rev.1 §4.4.3); IOV closes at the CRR
STAGES = ("MDR", "PRR", "SRR", "PDR", "CDR", "QR", "AR", "ORR", "FRR", "LRR", "CRR", "ELR", "MCR")
STAGE_ALIASES = {"IOV": "CRR"}

REQ_KEYS = {"id", "text", "type", "level", "parent", "rationale", "method", "verification_level",
            "closes_at", "owner", "status", "tbx", "config", "acceptance", "verification_model",
            "note", "title"}
TBX_KEYS = {"kind", "field", "due", "closed_at", "note"}
TRACE_KEYS = {"key", "keys", "number", "derive", "refs", "raw_refs", "compare", "threshold",
              "unit", "manual", "all_equal", "note"}
EVIDENCE_KEYS = {"id", "requirement", "kind", "document", "tool", "configuration_tag", "result",
                 "produced_by", "checked_by", "test", "model", "date", "note"}
VCD_LINE_KEYS = {"id", "level", "method", "closes_at", "status", "evidence", "text", "parent",
                 "verification_level", "note"}


class SchemaError(ValueError):
    """A file does not follow its schema (unknown key, missing field, bad value)."""


@dataclass
class TBX:
    kind: str                    # TBD | TBC
    field: str = ""
    due: str = ""                # review by which it must close
    closed_at: str = ""          # review at which it closed ("" = still open)
    note: str = ""


@dataclass
class Trace:
    """One ``config:`` entry: how to read (or derive) a value and the check it must pass."""
    key: str = ""
    keys: list[str] = field(default_factory=list)
    number: str = ""
    derive: str = ""
    refs: dict[str, str] = field(default_factory=dict)
    raw_refs: dict[str, str] = field(default_factory=dict)
    compare: str = ""
    threshold: Any = None
    unit: str = ""
    manual: str = ""
    all_equal: bool = False
    note: str = ""

    @property
    def kind(self) -> str:
        if self.manual:
            return "manual"
        if self.derive:
            return "derived"
        if self.number:
            return "number"
        if self.keys:
            return "keys"
        if self.key:
            return "config"
        return "none"


@dataclass
class Requirement:
    id: str
    text: str
    level: str
    parent: list[str] = field(default_factory=list)
    method: list[str] = field(default_factory=list)
    type: str = ""
    rationale: str = ""
    verification_level: str = ""
    closes_at: str = ""
    owner: str = ""
    status: str = "draft"
    tbx: list[TBX] = field(default_factory=list)
    config: list[Trace] = field(default_factory=list)
    acceptance: str = ""
    verification_model: str = ""
    note: str = ""
    title: str = ""
    spec: str = ""
    source: str = ""             # file the record came from

    @property
    def code(self) -> str:
        return LEVEL_CODES.get(self.level, self.level)

    def as_record(self) -> dict:
        """The record as it would be written in a requirements file (round-trip form)."""
        d: dict[str, Any] = {"id": self.id, "text": self.text, "level": self.level}
        for k in ("type", "title", "rationale", "verification_level", "closes_at", "owner",
                  "acceptance", "verification_model", "note"):
            if getattr(self, k):
                d[k] = getattr(self, k)
        d["parent"] = list(self.parent)
        d["method"] = list(self.method)
        d["status"] = self.status
        if self.tbx:
            d["tbx"] = [{k: v for k, v in t.__dict__.items() if v} for t in self.tbx]
        if self.config:
            d["config"] = [_trace_record(t) for t in self.config]
        return d


def _trace_record(t: Trace) -> dict:
    out = {}
    for k in ("key", "keys", "number", "derive", "refs", "raw_refs", "compare", "threshold", "unit",
              "manual", "all_equal", "note"):
        v = getattr(t, k)
        if v not in ("", None, [], {}, False):
            out[k] = v
    return out


@dataclass
class Evidence:
    id: str
    requirement: str
    kind: str
    document: str = ""
    tool: str = ""
    configuration_tag: str = ""
    result: str = "pass"          # pass | fail | auto (read the referenced result file)
    produced_by: str = ""
    checked_by: str = ""
    test: str = ""
    model: str = ""
    date: str = ""
    note: str = ""
    base: str = ""                # directory of the evidence file (for relative documents)


@dataclass
class VcdLine:
    id: str
    level: str
    method: list[str]
    closes_at: str
    status: str
    evidence: str = ""
    text: str = ""
    parent: list[str] = field(default_factory=list)
    verification_level: str = ""
    note: str = ""


# ---------------------------------------------------------------------------- helpers
def norm_level(v: Any, where: str) -> str:
    s = str(v or "").strip()
    low = s.lower()
    if low in LEVELS:
        return low
    if low in LEVEL_ALIASES:
        return LEVEL_ALIASES[low]
    raise SchemaError(f"{where}: level {v!r} is not one of {LEVELS} or {sorted(LEVEL_ALIASES)}")


def norm_methods(v: Any, where: str) -> list[str]:
    if v in (None, ""):
        return []
    items = v if isinstance(v, list) else [x for x in str(v).replace("+", ",").split(",")]
    out = []
    for m in items:
        m = str(m).strip().upper()
        if not m:
            continue
        if m not in METHODS:
            raise SchemaError(f"{where}: method {m!r} is not one of {METHODS}")
        out.append(m)
    return out


def norm_stage(v: Any, where: str) -> str:
    if v in (None, ""):
        return ""
    s = str(v).strip().upper()
    s = STAGE_ALIASES.get(s, s)
    if s not in STAGES and s != "OPEN":
        raise SchemaError(f"{where}: review {v!r} is not one of {STAGES} (or IOV)")
    return s


def norm_status(v: Any, where: str) -> str:
    s = str(v or "draft").strip().lower()
    if s not in STATUSES:
        raise SchemaError(f"{where}: status {v!r} is not one of {STATUSES}")
    return s


def norm_ref(ref: str) -> str:
    """``subsystems/prop.yaml#propellant_mass_kg`` (Appendix B form) -> ``...yaml:propellant_mass_kg``."""
    ref = str(ref).strip()
    if "#" in ref and ".yaml#" in ref:
        ref = ref.replace(".yaml#", ".yaml:", 1)
    return ref


def _as_list(v: Any) -> list:
    if v in (None, ""):
        return []
    return list(v) if isinstance(v, (list, tuple)) else [v]


def _check_keys(d: dict, allowed: set[str], where: str) -> None:
    if not isinstance(d, dict):
        raise SchemaError(f"{where}: expected a mapping")
    unknown = set(d) - allowed
    if unknown:
        raise SchemaError(f"{where}: unknown keys {sorted(unknown)}")


def _read(path: Path, schema: str, top: set[str]) -> dict:
    doc = without_meta(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if not isinstance(doc, dict):
        raise SchemaError(f"{path}: a {schema} file is a mapping")
    if doc.get("schema") != schema:
        raise SchemaError(f"{path}: schema is {doc.get('schema')!r}, expected {schema!r}")
    _check_keys(doc, top | {"schema"}, str(path))
    return doc


def parse_trace(d: Any, where: str) -> Trace:
    if isinstance(d, str):
        d = {"key": d}
    _check_keys(d, TRACE_KEYS, where)
    if isinstance(d.get("threshold"), (int, float)) and not isinstance(d.get("threshold"), bool) and d.get("unit"):
        d = dict(d, threshold=f"{d['threshold']} {d['unit']}")      # Appendix B form: threshold + unit
    t = Trace(key=norm_ref(d.get("key", "")), keys=[norm_ref(k) for k in _as_list(d.get("keys"))],
              number=str(d.get("number", "") or ""), derive=str(d.get("derive", "") or ""),
              refs={str(k): norm_ref(v) for k, v in (d.get("refs") or {}).items()},
              raw_refs={str(k): norm_ref(v) for k, v in (d.get("raw_refs") or {}).items()},
              compare=str(d.get("compare", "") or ""), threshold=d.get("threshold"),
              unit=str(d.get("unit", "") or ""), manual=str(d.get("manual", "") or ""),
              all_equal=bool(d.get("all_equal", False)), note=str(d.get("note", "") or ""))
    if t.kind not in ("manual", "none") and t.threshold is not None and not t.compare:
        raise SchemaError(f"{where}: a threshold needs a comparator (compare: '>=', '<=', '==', 'range', ...)")
    if t.compare and t.compare not in ("==", "!=", "<=", ">=", "<", ">", "range"):
        raise SchemaError(f"{where}: comparator {t.compare!r} unknown")
    return t


def parse_requirement(d: dict, where: str, spec: str = "", source: str = "") -> Requirement:
    _check_keys(d, REQ_KEYS, where)
    for k in ("id", "text", "level"):
        if not d.get(k):
            raise SchemaError(f"{where}: field {k!r} is required")
    rid = str(d["id"]).strip()
    w = f"{where} ({rid})"
    tbx = []
    for i, t in enumerate(_as_list(d.get("tbx"))):
        _check_keys(t, TBX_KEYS, f"{w}.tbx[{i}]")
        kind = str(t.get("kind", "")).upper()
        if kind not in ("TBD", "TBC", "TBR"):
            raise SchemaError(f"{w}.tbx[{i}]: kind must be TBD, TBC or TBR")
        tbx.append(TBX(kind=kind, field=str(t.get("field", "") or ""),
                       due=norm_stage(t.get("due"), f"{w}.tbx[{i}].due"),
                       closed_at=norm_stage(t.get("closed_at"), f"{w}.tbx[{i}].closed_at"),
                       note=str(t.get("note", "") or "")))
    return Requirement(
        id=rid, text=" ".join(str(d["text"]).split()), level=norm_level(d["level"], w),
        parent=[str(p).strip() for p in _as_list(d.get("parent"))],
        method=norm_methods(d.get("method"), w), type=str(d.get("type", "") or ""),
        rationale=" ".join(str(d.get("rationale", "") or "").split()),
        verification_level=str(d.get("verification_level", "") or ""),
        closes_at=norm_stage(d.get("closes_at"), w), owner=str(d.get("owner", "") or ""),
        status=norm_status(d.get("status"), w), tbx=tbx,
        config=[parse_trace(t, f"{w}.config[{i}]") for i, t in enumerate(_as_list(d.get("config")))],
        acceptance=str(d.get("acceptance", "") or ""),
        verification_model=str(d.get("verification_model", "") or ""),
        note=str(d.get("note", "") or ""), title=str(d.get("title", "") or ""), spec=spec, source=source)


def _files(path: str | Path) -> list[Path]:
    p = Path(path)
    if p.is_dir():
        return sorted(x for x in p.rglob("*.yaml") if x.is_file())
    if p.is_file():
        return [p]
    raise FileNotFoundError(f"{p}: no such file or directory")


def _schema_of(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            return s.split(":", 1)[1].strip() if s.startswith("schema:") else ""
    return ""


def load_requirements(path: str | Path | Iterable[str | Path]) -> list[Requirement]:
    """Requirements from one file, a directory (every ``*.yaml`` with the requirements schema)
    or a list of those. Duplicate identifiers across files are kept; :func:`graph.structure`
    reports them."""
    paths = [path] if isinstance(path, (str, Path)) else list(path)
    out: list[Requirement] = []
    for p in paths:
        for f in _files(p):
            if Path(p).is_dir() and _schema_of(f) != REQ_SCHEMA:
                continue
            doc = _read(f, REQ_SCHEMA, {"spec", "title", "requirements", "note", "expect_children"})
            spec = str(doc.get("spec", f.stem))
            for i, r in enumerate(doc.get("requirements") or []):
                out.append(parse_requirement(r, f"{f.name}: requirements[{i}]", spec, str(f)))
    return out


def expect_children_of(path: str | Path) -> list[str] | None:
    """The ``expect_children`` levels a requirements file declares (first file that does)."""
    for f in _files(path):
        if _schema_of(f) == REQ_SCHEMA:
            doc = yaml.safe_load(f.read_text(encoding="utf-8"))
            if doc.get("expect_children"):
                return [norm_level(x, str(f)) for x in doc["expect_children"]]
    return None


def load_evidence(path: str | Path | Iterable[str | Path]) -> list[Evidence]:
    paths = [path] if isinstance(path, (str, Path)) else list(path)
    out: list[Evidence] = []
    for p in paths:
        for f in _files(p):
            if Path(p).is_dir() and _schema_of(f) != EVIDENCE_SCHEMA:
                continue
            doc = _read(f, EVIDENCE_SCHEMA, {"evidence", "note"})
            for i, e in enumerate(doc.get("evidence") or []):
                w = f"{f.name}: evidence[{i}]"
                _check_keys(e, EVIDENCE_KEYS, w)
                for k in ("id", "requirement", "kind"):
                    if not e.get(k):
                        raise SchemaError(f"{w}: field {k!r} is required")
                kind = str(e["kind"]).lower()
                if kind not in ("test", "analysis", "inspection", "review", "demonstration"):
                    raise SchemaError(f"{w}: kind {kind!r} unknown")
                res = str(e.get("result", "pass")).lower()
                if res not in ("pass", "fail", "auto"):
                    raise SchemaError(f"{w}: result must be pass, fail or auto")
                out.append(Evidence(id=str(e["id"]), requirement=str(e["requirement"]), kind=kind,
                                    document=str(e.get("document", "") or ""),
                                    tool=str(e.get("tool", "") or ""),
                                    configuration_tag=str(e.get("configuration_tag", "") or ""),
                                    result=res, produced_by=str(e.get("produced_by", "") or ""),
                                    checked_by=str(e.get("checked_by", "") or ""),
                                    test=str(e.get("test", "") or ""), model=str(e.get("model", "") or ""),
                                    date=str(e.get("date", "") or ""), note=str(e.get("note", "") or ""),
                                    base=str(f.parent)))
    return out


def load_vcd(path: str | Path) -> tuple[list[VcdLine], dict]:
    """A ``c2o.se_trace.vcd/1`` file: returns the lines and the header (title, stages, at)."""
    f = Path(path)
    doc = _read(f, VCD_SCHEMA, {"title", "stages", "at", "lines", "note", "source"})
    lines = []
    for i, d in enumerate(doc.get("lines") or []):
        w = f"{f.name}: lines[{i}]"
        _check_keys(d, VCD_LINE_KEYS, w)
        for k in ("id", "level", "closes_at", "status"):
            if not d.get(k):
                raise SchemaError(f"{w}: field {k!r} is required")
        lines.append(VcdLine(id=str(d["id"]), level=norm_level(d["level"], w),
                             method=norm_methods(d.get("method"), w),
                             closes_at=norm_stage(d["closes_at"], w), status=norm_status(d["status"], w),
                             evidence=str(d.get("evidence", "") or ""), text=str(d.get("text", "") or ""),
                             parent=[str(p) for p in _as_list(d.get("parent"))],
                             verification_level=str(d.get("verification_level", "") or ""),
                             note=str(d.get("note", "") or "")))
    header = {k: doc.get(k) for k in ("title", "stages", "at", "note", "source") if doc.get(k) is not None}
    if "stages" in header:
        header["stages"] = [norm_stage(s, f"{f.name}: stages") for s in header["stages"]]
    if "at" in header:
        header["at"] = norm_stage(header["at"], f"{f.name}: at")
    return lines, header


def lines_from_requirements(reqs: list[Requirement]) -> list[VcdLine]:
    return [VcdLine(id=r.id, level=r.level, method=list(r.method), closes_at=r.closes_at,
                    status=r.status, text=r.text, parent=list(r.parent),
                    verification_level=r.verification_level) for r in reqs]


def file_schema(path: str | Path) -> str:
    """The schema string of a file (first non-comment line)."""
    return _schema_of(Path(path))
