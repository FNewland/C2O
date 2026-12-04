"""Requirement quality rules.

Two rule sets:

* ``d2`` (default): the data file ``data/rules/d2_ecss_10_06c.yaml``, the ECSS-E-ST-10-06C
  clause 8.3.3 term list and the NASA SEH Appendix C checks exactly as D2 Chapter 2 applies
  them, so the tool and the chapter give the same findings;
* ``spacecdf``: SpaceCDF's own engine (``spacecdf_server.services.requirement_quality``,
  MIT, driven by ``design/configs/requirement_rules.yaml``: EARS patterns and a pinned INCOSE
  GtWR subset). It is imported from the C2O checkout when it is there, so the two tools
  apply one rule set (D2 Appendix B.3); it is never copied into this package.

A user may also pass the path of their own rule file (schema ``c2o.se_trace.rules/1``).
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

from .model import Requirement

RULES_DIR = Path(__file__).resolve().parent / "data" / "rules"
SHIPPED = {"d2": RULES_DIR / "d2_ecss_10_06c.yaml"}
KINDS = ("words", "no_modal", "multi_modal", "compound_d2", "no_number", "regex")


@dataclass
class Finding:
    id: str            # requirement id
    rule: str
    severity: str
    message: str


@dataclass
class RuleSet:
    id: str
    name: str
    source: str
    rules: list[dict]
    path: str = ""

    def check(self, r: Requirement) -> list[Finding]:
        return check_requirement(r, self)


def load_rules(name_or_path: str = "d2") -> RuleSet:
    path = SHIPPED.get(name_or_path, Path(name_or_path))
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.se_trace.rules/1":
        raise ValueError(f"{path}: schema must be c2o.se_trace.rules/1")
    unknown = set(doc) - {"schema", "id", "name", "source", "url", "status", "date_checked", "note", "rules"}
    if unknown:
        raise ValueError(f"{path}: unknown keys {sorted(unknown)}")
    for r in doc["rules"]:
        if r.get("kind") not in KINDS:
            raise ValueError(f"{path}: rule {r.get('id')}: kind must be one of {KINDS}")
    return RuleSet(doc.get("id", Path(path).stem), doc.get("name", ""), doc.get("source", ""),
                   doc["rules"], str(path))


_NUM_UNIT = re.compile(r"\d+(?:\.\d+)?\s*(?:%|db|w|v|m|km|kg|s|nm|hz|mb|mib|deg|c|wh)\b")


def _compound_d2(text: str) -> bool:
    """D2 Chapter 2's singularity heuristic (books/D2 analysis/ch02_requirements_metrics.py)."""
    low = text.lower()
    after = low.split(" shall ", 1)[-1]
    nums = _NUM_UNIT.findall(after)
    if " and a " in after:
        return True
    return (" and " in after and len(nums) >= 2 and "between" not in after and "each" not in after
            and "centred" not in after and "at " not in after.split(" and ")[0][-12:]
            and "rates" not in after)


def check_requirement(r: Requirement, rs: RuleSet) -> list[Finding]:
    t = r.text
    low = t.lower()
    out: list[Finding] = []
    n_shall = low.count(" shall ")
    for rule in rs.rules:
        kind, msg = rule["kind"], rule.get("message", rule["id"])
        if r.level in rule.get("skip_levels", []):
            continue
        hit = None
        if kind == "words":
            terms = [w for w in rule["words"] if re.search(r"\b" + re.escape(w.lower()) + r"\b", low)]
            if terms:
                hit = msg.format(terms=", ".join(terms))
        elif kind == "no_modal" and n_shall == 0:
            hit = msg
        elif kind == "multi_modal" and n_shall > 1:
            hit = msg
        elif kind == "compound_d2" and _compound_d2(t):
            hit = msg
        elif kind == "no_number" and not re.search(r"\d", t):
            hit = msg
        elif kind == "regex" and re.search(rule["pattern"], t, 0 if rule.get("case_sensitive") else re.I):
            hit = msg
        if hit:
            out.append(Finding(r.id, rule["id"], rule.get("severity", "warning"), hit))
    return out


# ------------------------------------------------------------------ SpaceCDF route
def spacecdf_engine(repo: Path | None = None):
    """Import SpaceCDF's requirement-quality module from the checkout (MIT); ``None`` if absent."""
    try:
        from spacecdf_server.services import requirement_quality as rq  # type: ignore
        return rq
    except ImportError:
        pass
    if repo is None:
        from c2o_core import eosat1
        repo = eosat1.find_repo_root(Path(__file__))
    if repo is None:
        return None
    for pkg in ("spacecdf-server", "spacecdf-common"):
        src = repo / "design" / "packages" / pkg / "src"
        if src.is_dir() and str(src) not in sys.path:
            sys.path.append(str(src))
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True       # read the checkout; write nothing into design/
    try:
        from spacecdf_server.services import requirement_quality as rq  # type: ignore
        return rq
    except Exception:   # pragma: no cover - a broken SpaceCDF checkout
        return None
    finally:
        sys.dont_write_bytecode = old


def check_spacecdf(reqs: list[Requirement], engine=None) -> list[Finding]:
    rq = engine or spacecdf_engine()
    if rq is None:
        raise RuntimeError("SpaceCDF (design/packages/spacecdf-server) is not available; use --rules d2")
    out = []
    for r in reqs:
        res = rq.check_text(r.text, "en")
        for f in res["findings"]:
            m = f["message"]["en"] if isinstance(f.get("message"), dict) else str(f.get("message"))
            out.append(Finding(r.id, f["id"], f["severity"], m))
    return out


def check_all(reqs: list[Requirement], rules: str = "d2") -> list[Finding]:
    if rules == "spacecdf":
        return check_spacecdf(reqs)
    rs = load_rules(rules)
    return [f for r in reqs for f in check_requirement(r, rs)]


def by_requirement(findings: list[Finding]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for f in findings:
        out.setdefault(f.id, []).append(f.message)
    return out
