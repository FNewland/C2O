"""Rule sets (data) and their evaluation against computed, declared and imported evidence.

The code holds no limits: each rule set is a YAML file (``c2o.compliance.rules/1``) in
``data/`` (listed in ``data/MANIFEST.yaml`` with its SHA-256) or a user file. A rule names a
*measure* from :data:`MEASURES`, a comparator, a limit (with a unit for dimensional measures),
optionally the *statistic* it is judged on (``worst`` by default; ESA's lifetime uses ``p50``)
and an ``applies_if`` condition on another measure. Each rule carries its clause and a status
``V`` (source read) or ``C`` (to confirm, flagged ``[TO CONFIRM]`` in reports).
"""
from __future__ import annotations

import operator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from ._core import manifest, units
from .text import Text

SCHEMA = "c2o.compliance.rules/1"

#: measure -> (dimension or None for a plain number or "bool", display unit)
MEASURES: dict[str, tuple[str | None, str]] = {
    "lifetime_post_mission": ("time", "yr"),
    "lifetime_natural": ("time", "yr"),
    "disposal_probability": (None, ""),
    "passivation_probability": (None, ""),
    "collision_probability_large_ops": (None, ""),
    "collision_probability_small_ops": (None, ""),
    "cumulative_pc_1cm_post_eol": (None, ""),
    "casualty_expectation": (None, ""),
    "smallest_dimension": ("length", "cm"),
    "apogee": ("length", "km"),
    "collision_avoidance_capability": ("bool", ""),
    # declared checklist measures of ISED SMSE-009-26 (added 2026-12-15)
    "has_propulsion": ("bool", ""),
    "environment_assessment_radius": ("length", "km"),
    "ssa_registration": ("bool", ""),
    "collision_assessment_documented": ("bool", ""),
    "conjunction_procedures": ("bool", ""),
}

COMPARATORS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge,
               "==": operator.eq}
RULE_KEYS = {"id", "clause", "measure", "statistic", "comparator", "limit", "requirement",
             "requirement_fr", "status", "checked", "applies_if", "note", "note_fr", "source",
             "confidence", "kind"}
#: how a row's wording was obtained: read in the document for this tool, read through a fetched
#: copy for a research file, or assumed. Rows that are not "confirmed" should have status C.
CONFIDENCE = ("confirmed", "extracted", "assumed")
KINDS = ("requirement", "information")
SHIPPED = {"ised": "rules_ised", "esa": "rules_esa", "iadc": "rules_iadc", "fcc": "rules_fcc"}

PASS, FAIL, OPEN, NA, INFO = "pass", "FAIL", "open", "n/a", "info"


class RuleError(ValueError):
    pass


def parse_value(measure: str, value: Any, where: str = "") -> Any:
    """SI value of a measure: a string with units for dimensional measures, bool, or number."""
    if measure not in MEASURES:
        raise RuleError(f"{where}: unknown measure {measure!r}; known: {sorted(MEASURES)}")
    dim, _ = MEASURES[measure]
    if dim == "bool":
        if not isinstance(value, bool):
            raise RuleError(f"{where}: {measure} is true or false")
        return value
    if dim is None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise RuleError(f"{where}: {measure} is a plain number")
        return float(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        raise RuleError(f"{where}: {measure} needs a unit, for example \"{value} {MEASURES[measure][1]}\"")
    return units.parse(value, dim)


def display(measure: str, si: Any) -> str:
    """Value in the measure's display unit (``4.17 yr``, ``10 cm``, ``2.66e-05``)."""
    if si is None:
        return "-"
    dim, unit = MEASURES[measure]
    if dim == "bool":
        return "yes" if si else "no"
    if dim is None:
        return f"{si:.3g}"
    return f"{units.to(si, unit):.3g} {unit}"


@dataclass
class Rule:
    set_id: str
    id: str
    clause: str
    measure: str
    comparator: str
    limit: Any
    requirement: str
    requirement_fr: str = ""
    statistic: str = "worst"
    status: str = "C"
    checked: str = ""
    applies_if: dict | None = None
    note: str = ""
    note_fr: str = ""
    source: str = ""                 # where the row's wording was read
    confidence: str = ""             # one of CONFIDENCE ("" in files written before 2026-12-15)
    kind: str = "requirement"        # "information": listed in the report, never judged

    def text(self, lang: str | None = None) -> str:
        if lang == "fr" and self.requirement_fr:
            return self.requirement_fr
        return self.requirement

    def note_text(self, lang: str | None = None) -> str:
        if lang == "fr" and self.note_fr:
            return self.note_fr
        return self.note

    def limit_text(self) -> str:
        if self.kind == "information":
            return "-"
        return f"{self.comparator} {display(self.measure, self.limit)}"

    def passes(self, value: Any) -> bool:
        return bool(COMPARATORS[self.comparator](value, self.limit))


@dataclass
class RuleSet:
    id: str
    document: str
    url: str
    rules: list[Rule]
    note: str = ""
    path: Path | None = None


def _build(doc: dict, where: str, path: Path | None) -> RuleSet:
    if doc.get("schema") != SCHEMA:
        raise RuleError(f"{where}: schema must be {SCHEMA}")
    unknown = set(doc) - {"schema", "id", "document", "url", "note", "rules"}
    if unknown:
        raise RuleError(f"{where}: unknown keys {sorted(unknown)}")
    sid = str(doc["id"])
    rules = []
    for i, r in enumerate(doc.get("rules") or []):
        w = f"{where} rules[{i}]"
        bad = set(r) - RULE_KEYS
        if bad:
            raise RuleError(f"{w}: unknown keys {sorted(bad)}")
        kind = str(r.get("kind", "requirement"))
        if kind not in KINDS:
            raise RuleError(f"{w}: kind must be one of {KINDS}")
        conf = str(r.get("confidence", "") or "")
        if conf and conf not in CONFIDENCE:
            raise RuleError(f"{w}: confidence must be one of {CONFIDENCE}")
        meta = {"note": " ".join(str(r.get("note", "") or "").split()),
                "note_fr": " ".join(str(r.get("note_fr", "") or "").split()),
                "source": str(r.get("source", "") or ""), "confidence": conf, "kind": kind}
        if kind == "information":
            bad = set(r) & {"measure", "comparator", "limit", "statistic", "applies_if"}
            if bad:
                raise RuleError(f"{w}: an information row has no {sorted(bad)}")
            rules.append(Rule(sid, str(r["id"]), str(r.get("clause", "")), "", "", None,
                              r.get("requirement", ""), r.get("requirement_fr", ""), "",
                              str(r.get("status", "C")), str(r.get("checked", "")), None, **meta))
            continue
        if r["comparator"] not in COMPARATORS:
            raise RuleError(f"{w}: comparator must be one of {sorted(COMPARATORS)}")
        cond = r.get("applies_if")
        if cond:
            bad = set(cond) - {"measure", "comparator", "limit", "statistic"}
            if bad:
                raise RuleError(f"{w}.applies_if: unknown keys {sorted(bad)}")
            cond = {"measure": cond["measure"], "comparator": cond["comparator"],
                    "statistic": cond.get("statistic", "worst"),
                    "limit": parse_value(cond["measure"], cond["limit"], f"{w}.applies_if")}
        rules.append(Rule(sid, str(r["id"]), str(r.get("clause", "")), r["measure"], r["comparator"],
                          parse_value(r["measure"], r["limit"], w), r.get("requirement", ""),
                          r.get("requirement_fr", ""), r.get("statistic", "worst"),
                          str(r.get("status", "C")), str(r.get("checked", "")), cond, **meta))
    return RuleSet(sid, str(doc.get("document", "")), str(doc.get("url", "")), rules,
                   str(doc.get("note", "")), path)


def load_rules(id_or_path: str | Path) -> RuleSet:
    """A shipped rule set by id (``ised``, ``esa``, ``iadc``, ``fcc``) or a user file path."""
    key = str(id_or_path)
    if key in SHIPPED:
        m = manifest()
        return _build(m.load_yaml(SHIPPED[key]), key, m.path_of(SHIPPED[key]))
    p = Path(id_or_path)
    if not p.is_file():
        raise RuleError(f"{key}: not a shipped rule set ({sorted(SHIPPED)}) nor a file")
    return _build(yaml.safe_load(p.read_text(encoding="utf-8")), str(p), p)


def shipped() -> dict[str, Path]:
    m = manifest()
    return {k: m.path_of(v) for k, v in SHIPPED.items()}


# ----------------------------------------------------------------------------- evidence values
@dataclass
class Evidence:
    """Values of one measure: statistic -> SI value, with the method that produced them."""
    measure: str
    values: dict[str, Any] = field(default_factory=dict)
    method: Any = ""                # text or a Text cell
    kind: str = "computed"          # computed / declared / imported

    def pick(self, statistic: str, comparator: str, condition: bool = False) -> tuple[Any, Any] | None:
        """Value for a statistic. ``worst``: the largest value under a ceiling (< or <=), the
        smallest under a floor; for a condition (``condition=True``) the value that makes the
        rule apply (the largest for > or >=)."""
        if statistic in self.values:
            return self.values[statistic], statistic
        if statistic != "worst":
            return None
        if not self.values:
            return None
        vals = list(self.values.items())
        if len(vals) == 1 or any(isinstance(v, bool) for _, v in vals):
            return vals[0][1], vals[0][0]
        upper = comparator in ("<", "<=")          # a ceiling: the worst value is the largest
        if condition:
            upper = not upper
        k, v = (max if upper else min)(vals, key=lambda kv: kv[1])
        return v, Text("compliance.stat.worst_of", {"case": k})


def evaluate(rule: Rule, evidence: dict[str, Evidence]) -> dict:
    """Verdict of one rule: pass / FAIL / open (no value) / n/a (condition not met)."""
    row = {"set": rule.set_id, "rule": rule.id, "clause": rule.clause, "measure": rule.measure,
           "requirement": rule.requirement, "limit": rule.limit_text(), "status": rule.status,
           "value": None, "value_text": "-", "statistic": rule.statistic, "method": "",
           "verdict": OPEN, "source": rule.source, "confidence": rule.confidence, "kind": rule.kind,
           "note": rule.note}
    if rule.kind == "information":
        row["verdict"] = INFO
        return row
    if rule.applies_if:
        c = rule.applies_if
        ev = evidence.get(c["measure"])
        got = ev.pick(c.get("statistic", "worst"), c["comparator"], condition=True) if ev else None
        if got is None:
            row["method"] = Text("compliance.method.condition_open", {"measure": c["measure"]})
            return row
        if not COMPARATORS[c["comparator"]](got[0], c["limit"]):
            row["verdict"] = NA
            row["method"] = Text("compliance.method.condition_false", {
                "measure": c["measure"], "value": display(c["measure"], got[0]),
                "limit": f"{c['comparator']} {display(c['measure'], c['limit'])}"})
            return row
    ev = evidence.get(rule.measure)
    got = ev.pick(rule.statistic, rule.comparator) if ev else None
    if got is None:
        if ev:
            row["method"] = Text("compliance.method.stat_missing", {
                "stat": rule.statistic, "available": ", ".join(ev.values) or "-"})
        return row
    value, stat = got
    row.update({"value": value, "value_text": display(rule.measure, value), "statistic": stat,
                "method": ev.method, "kind": ev.kind, "verdict": PASS if rule.passes(value) else FAIL})
    return row


# ----------------------------------------------------------------------------- imported results
EVIDENCE_SCHEMA = "c2o.compliance.evidence/1"


@dataclass
class Imported:
    tool: str
    version: str
    date: str
    file: str
    note: str
    values: dict[str, dict[str, Any]]      # measure -> statistic -> SI value


def load_evidence(path: str | Path) -> Imported:
    """A result of a standard tool (DAS, DRAMA/OSCAR, ARES, SARA, MASTER, ORDEM) typed in YAML.

    ``results: [{measure, statistic (default value), value}]`` where ``value`` carries a unit
    for dimensional measures. The tool's own output file is named in ``file`` (not parsed).
    """
    p = Path(path)
    doc = yaml.safe_load(p.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != EVIDENCE_SCHEMA:
        raise RuleError(f"{p}: schema must be {EVIDENCE_SCHEMA}")
    unknown = set(doc) - {"schema", "tool", "version", "date", "file", "note", "results"}
    if unknown:
        raise RuleError(f"{p}: unknown keys {sorted(unknown)}")
    if not doc.get("tool"):
        raise RuleError(f"{p}: every imported result needs the tool that produced it")
    vals: dict[str, dict[str, Any]] = {}
    for i, r in enumerate(doc.get("results") or []):
        bad = set(r) - {"measure", "statistic", "value", "note"}
        if bad:
            raise RuleError(f"{p} results[{i}]: unknown keys {sorted(bad)}")
        vals.setdefault(r["measure"], {})[str(r.get("statistic", "value"))] = \
            parse_value(r["measure"], r["value"], f"{p} results[{i}]")
    return Imported(str(doc["tool"]), str(doc.get("version", "")), str(doc.get("date", "")),
                    str(doc.get("file", "")), str(doc.get("note", "")), vals)
