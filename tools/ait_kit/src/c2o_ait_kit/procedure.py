"""Operations card -> AIT test procedure (ECSS-E-ST-10-03C Rev.1 Annex C TPRO content),
emitted as MCS canonical steps plus a Markdown step table for the as-run record.

The conversion is the routine of V1 section 7.4.1:

1. every ``**TC:**`` line becomes a ``command`` step (arguments encoded where the
   catalogue says how; service, subtype and func_id checked against it);
2. every ``**Verify:**`` line in the constrained form becomes ``tlm_check`` steps
   placed where the card puts it, i.e. straight after the command it verifies
   (V1 7.4 item 2: the order inside a step is kept); the rest become operator
   GO/NO-GO steps, so the as-run record still has a line to sign;
3. each card step carries its ground class (G bench as is, S needs a stimulus,
   O orbit only) from the case file;
4. the AIT header (item under test, set-up, GSE, limit set, run identifier, ...)
   comes from the case file.

Every reference is checked against the TC/TM catalogues: unknown mnemonics or
parameters, a name that disagrees with its identifier, a service/subtype/func_id
that disagrees with the catalogue are errors; a GET_PARAM whose comment shares
no word with the catalogue entry (V1 finding V1-DR-08) and unit disagreements
are warnings for a reader.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from . import canonical, criteria
from .card import Card, CardStep
from .catalog import Catalogue

CLASSES = ("G", "S", "O")
_TC = re.compile(r"^`([^`]+)`\s*(.*)$")
_HEAD = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_]*)\s*(?:\((.*)\))?\s*$")
_ANN = re.compile(r"\(\s*Service\s+(\d+)\s*,\s*Subtype\s+(\d+)\s*(?:,\s*func(?:_id)?\s*[= ]\s*(\d+))?\s*\)")
_COMMENT = re.compile(r"\)\s*(?:—|–|--+|-)\s*(.+)$")
_BRANCH = re.compile(r"^`([^`]+)`\s*->\s*GO\s*`([^`]+)`\s*\|\s*NO-?GO\s*`([^`]+)`(.*)$")
_LABEL = re.compile(r"^`([A-Za-z0-9_.\-]+)`")
_STOP = {"the", "and", "for", "from", "with", "per", "via", "total", "value", "values", "status",
         "request", "read", "check", "current", "brief", "test", "restore", "only", "line", "was",
         "off", "entry", "if", "at"}


@dataclass
class Finding:
    severity: str          # error, warning, info
    code: str
    ref: str
    message: str

    def as_dict(self) -> dict:
        return {"severity": self.severity, "code": self.code, "ref": self.ref, "message": self.message}


@dataclass
class TestProcedure:
    id: str
    version: str
    title: str
    card: Card
    steps: list[dict]
    findings: list[Finding] = field(default_factory=list)
    counts: dict[str, Any] = field(default_factory=dict)
    classification: dict[str, tuple[str, str]] = field(default_factory=dict)
    header: dict[str, Any] = field(default_factory=dict)
    provenance: dict[str, str] = field(default_factory=dict)
    options: dict[str, Any] = field(default_factory=dict)

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "error"]

    def canonical(self) -> dict:
        """The procedure in the MCS canonical form (``schema_version: 1``)."""
        return {"schema_version": canonical.SCHEMA_VERSION, "id": self.id, "name": self.title,
                "description": f"{self.id} v{self.version}, derived from {self.card.id} "
                               f"({self.card.title}) by c2o_ait_kit",
                "steps": self.steps}

    def step_by_ref(self, ref: str) -> dict:
        for s in self.steps:
            if s.get("ref") == ref:
                return s
        raise KeyError(ref)


# ------------------------------------------------------------------ helpers
def _value(text: str):
    t = text.strip().strip("'\"")
    try:
        return int(t, 16) if t.lower().startswith("0x") else int(t)
    except ValueError:
        try:
            return float(t)
        except ValueError:
            return t


def parse_tc(text: str) -> dict:
    """``HK_REQUEST(sid=1)` (Service 3, Subtype 27) — comment`` -> parts."""
    m = _TC.match(text)
    if not m:
        return {"mnemonic": None, "raw": text}
    span, rest = m.group(1), m.group(2)
    mh = _HEAD.match(span)
    out = {"span": span, "raw": text, "mnemonic": mh.group(1) if mh else span.strip(), "args": {},
           "service": None, "subtype": None, "func_id": None, "comment": ""}
    if mh and mh.group(2):
        for part in mh.group(2).split(","):
            if "=" in part:
                k, v = part.split("=", 1)
                out["args"][k.strip()] = _value(v)
            elif part.strip():
                out["args"][f"arg{len(out['args'])}"] = _value(part)
    ma = _ANN.search(rest)
    if ma:
        out["service"], out["subtype"] = int(ma.group(1)), int(ma.group(2))
        out["func_id"] = int(ma.group(3)) if ma.group(3) else None
        tail = rest[ma.end():]
    else:
        tail = rest
    mc = re.search(r"^\s*(?:—|–|--+|-)\s*(.+)$", tail)
    out["comment"] = mc.group(1).strip() if mc else ""
    return out


def _words(text: str) -> set[str]:
    return {w for w in re.split(r"[^a-z0-9]+", text.lower()) if len(w) >= 3 and w not in _STOP}


def _classification(spec, card: Card) -> dict[str, tuple[str, str]]:
    """Case-file classification -> {step id: (class, reason)}.

    ``spec`` is a string with one letter per card step ("GGSSSSG") or a mapping
    ``{step id: G | [G, reason] | {class: G, reason: ...}}``.
    """
    ids = [s.id for s in card.steps]
    if spec is None:
        return {}
    if isinstance(spec, str):
        if len(spec) != len(ids):
            raise ValueError(f"{card.id}: classification has {len(spec)} letters for {len(ids)} steps")
        out = {sid: (c, "") for sid, c in zip(ids, spec)}
    else:
        out = {}
        for k, v in spec.items():
            if isinstance(v, str):
                out[str(k)] = (v, "")
            elif isinstance(v, (list, tuple)):
                out[str(k)] = (str(v[0]), str(v[1]) if len(v) > 1 else "")
            else:
                out[str(k)] = (str(v["class"]), str(v.get("reason", "")))
        missing = set(ids) - set(out)
        extra = set(out) - set(ids)
        if missing or extra:
            raise ValueError(f"{card.id}: classification does not match the steps "
                             f"(missing {sorted(missing)}, unknown {sorted(extra)})")
    bad = {k: c for k, (c, _) in out.items() if c not in CLASSES}
    if bad:
        raise ValueError(f"{card.id}: classes must be G, S or O: {bad}")
    return out


# ------------------------------------------------------------------ conversion
class _Builder:
    def __init__(self, card: Card, cat: Catalogue, grammar: str, approx_tolerance: dict | None,
                 operator_checks: str, step_notes: bool):
        self.card, self.cat = card, cat
        self.grammar, self.approx = grammar, approx_tolerance or {}
        self.op_mode, self.step_notes = operator_checks, step_notes
        self.steps: list[dict] = []
        self.findings: list[Finding] = []
        self.verifies: list[dict] = []
        self.n_tc = 0

    def add(self, sid: str, k: int, step: dict, cls: str | None) -> int:
        step = dict(step)
        step["ref"] = f"{sid}.{k}"
        step["card_step"] = sid
        if cls:
            step["ground"] = cls
        self.steps.append(step)
        return k + 1

    def find(self, sev, code, ref, msg):
        self.findings.append(Finding(sev, code, ref, msg))

    def command(self, sid: str, k: int, text: str) -> dict | None:
        ref = f"{sid}.{k}"
        tc = parse_tc(text)
        if not tc.get("mnemonic"):
            self.find("error", "TC_NO_MNEMONIC", ref, f"**TC:** line has no `MNEMONIC` span: {text[:70]!r}")
            return None
        mn = tc["mnemonic"]
        entry = self.cat.command(mn)
        if entry is None and self.cat.commands:
            self.find("error", "TC_UNKNOWN", ref, f"`{mn}` is not in commands/tc_catalog.yaml")
        svc, sub, fid = tc["service"], tc["subtype"], tc["func_id"]
        if entry:
            for key, got in (("service", svc), ("subtype", sub), ("func_id", fid)):
                want = entry.get(key)
                if got is not None and want is not None and int(want) != got:
                    self.find("error", "TC_MISMATCH", ref,
                              f"`{mn}` is annotated {key} {got} but the catalogue says {want}")
            svc = svc if svc is not None else entry.get("service")
            sub = sub if sub is not None else entry.get("subtype")
            fid = fid if fid is not None else entry.get("func_id")
        if svc is None or sub is None:
            self.find("error", "TC_NO_SERVICE", ref, f"`{mn}` has no service/subtype in the card or the catalogue")
            return None
        step: dict[str, Any] = {"type": "command", "service": int(svc), "subtype": int(sub),
                                "mnemonic": mn, "description": tc["span"] + (f" — {tc['comment']}" if tc["comment"] else "")}
        if fid is not None:
            step["func_id"] = int(fid)
        args = dict(tc["args"])
        carried = {"sid": 3, "store_id": 15, "param_id": 20, "value": 20, "address": 6, "data": 6}
        for key, service in carried.items():
            if key in args and int(svc) == service:
                step[key] = args.pop(key)
        if args:
            fields = (entry or {}).get("fields") or []
            names = [f["name"] for f in fields]
            ints = all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 255 for v in args.values())
            if fields and ints and set(args) <= set(names) and all(f.get("type") == "uint8" for f in fields
                                                                   if f["name"] in args) and int(svc) == 8:
                if [n for n in names if n in args] != names:
                    self.find("warning", "TC_ARGS_PARTIAL", ref,
                              f"`{mn}`: only {sorted(args)} of the fields {names} given")
                step["params"] = [int(args[n]) for n in names if n in args]
            else:
                step["args"] = args
                self.find("warning", "TC_ARGS_NOT_ENCODED", ref,
                          f"`{mn}` arguments {args} are carried as 'args' and not encoded; "
                          "set params or data_hex before running")
        if "param_id" in step:
            p = self.cat.param_id(step["param_id"]) if self.cat.params_by_id else None
            if p is None and self.cat.params_by_id:
                self.find("error", "TM_UNKNOWN_ID", ref, f"GET_PARAM 0x{step['param_id']:04X} is not in parameters.yaml")
            elif p is not None and tc["comment"]:
                cw = _words(tc["comment"])
                pw = _words(p["name"].replace(".", " ").replace("_", " ") + " " + str(p.get("description", "")))
                if cw and not (cw & pw):
                    self.find("warning", "GET_PARAM_COMMENT", ref,
                              f"comment '{tc['comment']}' does not match catalogue entry 0x{p['id']:04X} "
                              f"{p['name']} ({p.get('description', '')})")
        self.n_tc += 1
        return step

    def verify(self, sid: str, cls: str | None, k: int, text: str) -> int:
        ref0 = f"{sid}.{k}"
        v = criteria.parse(text, self.grammar, self.approx)
        unit = ""
        if v.parameter and self.cat.params_by_name:
            p = self.cat.param(v.parameter)
            if p is None:
                self.find("error", "TM_UNKNOWN", ref0, f"`{v.parameter}` is not in parameters.yaml")
            else:
                unit = str(p.get("units") or "")
                if v.param_id is not None and p["id"] != v.param_id:
                    self.find("error", "TM_ID_MISMATCH", ref0,
                              f"`{v.parameter}` is 0x{p['id']:04X} in the catalogue, the card says 0x{v.param_id:04X}")
                if not criteria.unit_matches(v.unit, unit):
                    self.find("warning", "TM_UNIT", ref0,
                              f"`{v.parameter}` criterion in {v.unit!r}, catalogue unit {unit!r}")
        if v.approximate:
            self.find("warning", "APPROXIMATE", ref0, f"{v.parameter}: {v.reason}")
        rec = {"ref": ref0, "card_step": sid, "ground": cls, "text": text, "parameter": v.parameter,
               "convertible": v.convertible, "form": v.form, "n_checks": len(v.checks), "reason": v.reason}
        self.verifies.append(rec)
        if v.convertible:
            for j, c in enumerate(v.checks):
                c = dict(c, ait="verify", unit=unit or v.unit, verify_line=ref0,
                         description=f"Verify: {v.parameter} {c['condition']} {c['value']}")
                if j == 0 and len(v.checks) == 2:
                    c["pair"] = "lo"
                elif j == 1:
                    c["pair"] = "hi"
                k = self.add(sid, k, c, cls)
            return k
        if self.op_mode == "note":
            return self.add(sid, k, {"type": "note", "text": f"VERIFY (operator): {text}", "ait": "operator_check"}, cls)
        return self.add(sid, k, {"type": "go_nogo", "label": f"VERIFY (operator): {text}",
                                 "ait": "operator_check"}, cls)

    def step(self, st: CardStep, cls: str | None) -> None:
        k = 0
        if self.step_notes:
            k = self.add(st.id, k, {"type": "note", "text": f"Step {st.id} — {st.title}", "ait": "step"}, cls)
        else:
            k = 1
        for it in st.items:
            if it.kind == "tc":
                s = self.command(st.id, k, it.text)
                if s is not None:
                    k = self.add(st.id, k, dict(s, ait="tc"), cls)
            elif it.kind == "verify":
                k = self.verify(st.id, cls, k, it.text)
            elif it.kind == "action":
                k = self.add(st.id, k, {"type": "note", "text": f"Action: {it.text}", "ait": "action"}, cls)
            elif it.kind == "gonogo":
                k = self.add(st.id, k, {"type": "go_nogo", "label": it.text, "ait": "card_gonogo"}, cls)
            elif it.kind == "label":
                m = _LABEL.match(it.text)
                if m:
                    k = self.add(st.id, k, {"type": "label", "name": m.group(1), "ait": "label"}, cls)
            elif it.kind == "branch":
                m = _BRANCH.match(it.text)
                pred = criteria.parse(f"`{m.group(1)}`", "strict") if m else None
                if not m or not pred or not pred.checks:
                    self.find("error", "BAD_BRANCH", f"{st.id}.{k}", f"cannot read **BRANCH:** {it.text[:60]!r}")
                    continue
                c = pred.checks[0]
                b = {"type": "branch", "parameter": c["parameter"], "condition": c["condition"],
                     "value": c["value"], "timeout_s": c["timeout_s"], "on_true": m.group(2),
                     "on_false": m.group(3), "ait": "branch"}
                mx = re.search(r"max\s+(\d+)", m.group(4) or "", re.I)
                if mx:
                    b["max_taken"] = int(mx.group(1))
                k = self.add(st.id, k, b, cls)


def build(card: Card, cat: Catalogue, *, id: str | None = None, version: str = "1.0",
          title: str | None = None, include_steps: list | None = None, classification=None,
          grammar: str = "strict", approx_tolerance: dict | None = None,
          operator_checks: str = "go_nogo", step_notes: bool = True,
          header: dict | None = None) -> TestProcedure:
    """Build the AIT test procedure for one operations card."""
    if operator_checks not in ("go_nogo", "note"):
        raise ValueError("operator_checks must be 'go_nogo' or 'note'")
    cls = _classification(classification, card)
    keep = [str(s) for s in include_steps] if include_steps else [s.id for s in card.steps]
    unknown = set(keep) - {s.id for s in card.steps}
    if unknown:
        raise ValueError(f"{card.id}: include_steps names unknown steps {sorted(unknown)}")
    b = _Builder(card, cat, grammar, approx_tolerance, operator_checks, step_notes)
    for st in card.steps:
        if st.id in keep:
            b.step(st, cls.get(st.id, ("", ""))[0] or None)
    k = 1
    for it in card.trailing_labels:          # e.g. a STEP-END label written after the steps
        m = _LABEL.match(it.text)
        if m:
            k = b.add("end", k, {"type": "label", "name": m.group(1), "ait": "label"}, None)
    for p in canonical.validate(b.steps):
        b.find("error", "SCHEMA", "", p)
    proc = TestProcedure(id=id or f"AIT-{card.id}", version=str(version), title=title or card.title,
                         card=card, steps=b.steps, findings=b.findings, classification=cls,
                         header=dict(header or {}), provenance=dict(cat.provenance),
                         options={"grammar": grammar, "approx_tolerance": approx_tolerance or {},
                                  "operator_checks": operator_checks, "include_steps": keep})
    proc.counts = _counts(proc, b)
    return proc


def _counts(proc: TestProcedure, b: _Builder) -> dict:
    steps = proc.steps
    ver = b.verifies
    c = {"card_steps": len(proc.options["include_steps"]),
         "commands": sum(s["type"] == "command" for s in steps),
         "card_gonogo": sum(s.get("ait") == "card_gonogo" for s in steps),
         "verify_lines": len(ver),
         "verify_convertible": sum(v["convertible"] for v in ver),
         "verify_operator": sum(not v["convertible"] for v in ver),
         "tlm_checks": sum(s["type"] == "tlm_check" for s in steps),
         "approximate": sum(1 for f in proc.findings if f.code == "APPROXIMATE"),
         "actions": sum(s.get("ait") == "action" for s in steps),
         "canonical_steps": len(steps),
         "errors": len(proc.errors),
         "warnings": sum(f.severity == "warning" for f in proc.findings)}
    if proc.classification:
        c["verify_by_class"] = {k: sum(1 for v in ver if v["ground"] == k) for k in CLASSES}
        kept = set(proc.options["include_steps"])
        c["steps_by_class"] = {k: sum(1 for sid, (cl, _) in proc.classification.items()
                                      if cl == k and sid in kept) for k in CLASSES}
    c["verify"] = ver
    return c


def skeleton_from_phase_a(test: dict, version: str = "0.1") -> dict:
    """SpaceCDF Phase A test entry (``services/ait.py`` DEFAULT_TESTS row) -> TPRO header.

    The Phase A limiting case of this tool: a test known only by its code, name,
    models, facility and requirement links becomes a procedure header with no
    steps; every DRD heading the Phase A data cannot fill is left to complete.
    """
    reqs = []
    match = test.get("match") or {}
    for c in match.get("codes", []) or []:
        reqs.append({"id": c, "steps": []})
    return {"id": test["code"], "version": version, "title": test["name"],
            "item_under_test": {"model": ", ".join(test.get("models", [])), "level": test.get("level", "")},
            "facility": test.get("facility", ""), "requirements": reqs,
            "conditions": [test["level_source"]] if test.get("level_source") else [],
            "documentation": [f"verification stage {test.get('stage', '')}"], "steps": []}
