"""Risk register: scores, bands and the register summary a review pack prints.

A scoring scheme (``c2o.review_pack.risk_scheme/1`` in ``data/schemes/``, or the user's own file)
is either

* ``kind: score``  band from the product likelihood x consequence (D1's 5 x 5 matrix with four
  bands, as books/D2 Chapter 10 uses it), or
* ``kind: matrix`` band read from a likelihood-letter x severity table (the ECSS-M-ST-80C
  Figure 5-5 example index).

A register file (``c2o.review_pack.risks/1``) holds the risks with their assessments by review::

    scheme: d1_5x5
    compare_scheme: ecss_m_st_80c_example      # optional second view (D2 Table 10.2)
    risks:
      - {id: R-01, title: ..., owner: ..., scores: {PDR: [5, 4], CDR: [2, 3]},
         status: open, mitigation: ..., disposition: RFD-001}

At a review the latest assessment at or before it is used; a risk with no assessment by then is
not yet in the register.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .reviews import order_of

SCHEME_SCHEMA = "c2o.review_pack.risk_scheme/1"
RISKS_SCHEMA = "c2o.review_pack.risks/1"
SCHEME_DIR = Path(__file__).resolve().parent / "data" / "schemes"
RISK_KEYS = {"id", "title", "cause", "event", "consequence_text", "owner", "likelihood", "consequence",
             "scores", "status", "mitigation", "disposition", "due", "note", "cost_impact"}
REGISTER_KEYS = {"schema", "title", "source", "note", "scheme", "compare_scheme", "risks", "kind", "basis"}
STATUSES = ("open", "mitigated", "accepted", "closed")


class RiskError(ValueError):
    pass


@dataclass
class Scheme:
    id: str
    name: str
    kind: str
    bands: list[dict]
    blocking: list[str]
    source: str = ""
    url: str = ""
    status: str = "C"
    date_checked: str = ""
    levels: tuple[int, int] = (5, 5)
    letters: list[str] = field(default_factory=list)
    matrix: dict[str, list[str]] = field(default_factory=dict)
    path: str = ""

    def band(self, likelihood: int, consequence: int) -> str:
        nl, nc = self.levels
        if not (1 <= likelihood <= nl and 1 <= consequence <= nc):
            raise RiskError(f"{self.id}: likelihood 1..{nl} and consequence 1..{nc} (got {likelihood}, {consequence})")
        if self.kind == "score":
            s = likelihood * consequence
            for b in self.bands:
                if s >= int(b["min_score"]):
                    return str(b["name"])
            raise RiskError(f"{self.id}: score {s} below every band")
        return self.matrix[self.letters[likelihood - 1]][consequence - 1]

    def cell(self, likelihood: int, consequence: int) -> str:
        return f"{self.letters[likelihood - 1]}{consequence}" if self.letters else f"L{likelihood}C{consequence}"

    def acceptable(self, band: str) -> bool:
        for b in self.bands:
            if b["name"] == band:
                return bool(b["acceptable"])
        raise RiskError(f"{self.id}: unknown band {band!r}")

    def band_names(self) -> list[str]:
        return [str(b["name"]) for b in self.bands]


def shipped_schemes() -> dict[str, Path]:
    return {p.stem: p for p in sorted(SCHEME_DIR.glob("*.yaml"))}


def load_scheme(name_or_path: str | Path) -> Scheme:
    p = shipped_schemes().get(str(name_or_path)) or Path(name_or_path)
    if not p.is_file():
        raise RiskError(f"no risk scheme {name_or_path!r} (shipped: {sorted(shipped_schemes())})")
    d = yaml.safe_load(p.read_text(encoding="utf-8"))
    if d.get("schema") != SCHEME_SCHEMA:
        raise RiskError(f"{p}: schema must be {SCHEME_SCHEMA}")
    allowed = {"schema", "id", "name", "source", "url", "status", "date_checked", "kind",
               "likelihood_levels", "consequence_levels", "likelihood_letters", "matrix", "bands",
               "blocking_bands", "likelihood_midpoint", "note"}
    bad = set(d) - allowed
    if bad:
        raise RiskError(f"{p}: unknown keys {sorted(bad)}")
    if d["kind"] not in ("score", "matrix"):
        raise RiskError(f"{p}: kind must be score or matrix")
    sc = Scheme(id=str(d["id"]), name=str(d.get("name", d["id"])), kind=d["kind"], bands=list(d["bands"]),
                blocking=[str(x) for x in d.get("blocking_bands", [])], source=str(d.get("source", "")),
                url=str(d.get("url", "")), status=str(d.get("status", "C")),
                date_checked=str(d.get("date_checked", "")),
                levels=(int(d.get("likelihood_levels", 5)), int(d.get("consequence_levels", 5))),
                letters=[str(x) for x in d.get("likelihood_letters", [])],
                matrix={str(k): [str(x) for x in v] for k, v in (d.get("matrix") or {}).items()}, path=str(p))
    if sc.kind == "matrix":
        if len(sc.letters) != sc.levels[0] or set(sc.matrix) != set(sc.letters):
            raise RiskError(f"{p}: the matrix needs one row per likelihood letter")
        names = set(sc.band_names())
        for row in sc.matrix.values():
            if len(row) != sc.levels[1] or not set(row) <= names:
                raise RiskError(f"{p}: matrix rows need {sc.levels[1]} cells naming known bands")
    return sc


@dataclass
class Risk:
    id: str
    title: str
    scores: dict[str, tuple[int, int]]
    status: str = "open"
    owner: str = ""
    mitigation: str = ""
    disposition: str = ""
    due: str = ""
    note: str = ""
    cause: str = ""
    event: str = ""
    consequence_text: str = ""

    def at(self, review: str | None) -> tuple[str, int, int] | None:
        """(review assessed, L, C) of the latest assessment at or before ``review``."""
        if "*" in self.scores:
            return ("*", *self.scores["*"])
        if review is None:
            k = max(self.scores, key=order_of)
            return (k, *self.scores[k])
        o = order_of(review)
        ok = [k for k in self.scores if order_of(k) <= o]
        if not ok:
            return None
        k = max(ok, key=order_of)
        return (k, *self.scores[k])


@dataclass
class Register:
    risks: list[Risk]
    scheme: Scheme
    compare: Scheme | None = None
    title: str = ""
    source: str = ""
    note: str = ""
    path: str = ""
    assumed: str = ""


def _pair(v: Any, where: str) -> tuple[int, int]:
    if not (isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in v)):
        raise RiskError(f"{where}: give [likelihood, consequence] as two integers")
    return int(v[0]), int(v[1])


def load_register(path: str | Path) -> Register:
    path = Path(path)
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(d, dict) or d.get("schema") != RISKS_SCHEMA:
        raise RiskError(f"{path}: schema must be {RISKS_SCHEMA}")
    bad = set(d) - REGISTER_KEYS
    if bad:
        raise RiskError(f"{path}: unknown keys {sorted(bad)}")
    base = path.parent

    def scheme(x):
        p = base / str(x)
        return load_scheme(p if p.is_file() else x)
    sc = scheme(d.get("scheme", "d1_5x5"))
    cmp_ = scheme(d["compare_scheme"]) if d.get("compare_scheme") else None
    risks, seen = [], set()
    for i, r in enumerate(d.get("risks") or []):
        w = f"{path}: risks[{i}]"
        bad = set(r) - RISK_KEYS
        if bad:
            raise RiskError(f"{w}: unknown keys {sorted(bad)}")
        rid = str(r.get("id", ""))
        if not rid or rid in seen:
            raise RiskError(f"{w}: missing or duplicate id {rid!r}")
        seen.add(rid)
        if "scores" in r:
            scores = {str(k): _pair(v, f"{w} scores.{k}") for k, v in r["scores"].items()}
            for k in scores:
                order_of(k)                      # unknown review names fail here
        elif "likelihood" in r and "consequence" in r:
            scores = {"*": _pair([r["likelihood"], r["consequence"]], w)}
        else:
            raise RiskError(f"{w}: give scores: {{REVIEW: [L, C]}} or likelihood and consequence")
        st = str(r.get("status", "open"))
        if st not in STATUSES:
            raise RiskError(f"{w}: status must be one of {STATUSES}")
        for k, (lk, cq) in scores.items():
            sc.band(lk, cq)
        risks.append(Risk(id=rid, title=str(r.get("title", "")), scores=scores, status=st,
                          owner=str(r.get("owner", "")), mitigation=str(r.get("mitigation", "")),
                          disposition=str(r.get("disposition", "")), due=str(r.get("due", "")),
                          note=str(r.get("note", "")), cause=str(r.get("cause", "")),
                          event=str(r.get("event", "")), consequence_text=str(r.get("consequence_text", ""))))
    return Register(risks, sc, cmp_, str(d.get("title", "")), str(d.get("source", "")), str(d.get("note", "")),
                    str(path), str(d.get("basis", "[ASSUMPTION]")) if d.get("kind") == "assumed" else "")


def assess(reg: Register, review: str | None = None) -> dict:
    """Rows sorted by score (then id), counts by band, sum of scores, blocking risks."""
    rows = []
    for r in reg.risks:
        a = r.at(review)
        if a is None or r.status == "closed":
            continue
        when, lk, cq = a
        band = reg.scheme.band(lk, cq)
        row = {"id": r.id, "title": r.title, "owner": r.owner, "assessed_at": when, "likelihood": lk,
               "consequence": cq, "score": lk * cq, "band": band,
               "acceptable": reg.scheme.acceptable(band), "status": r.status,
               "mitigation": r.mitigation, "disposition": r.disposition, "due": r.due}
        if reg.compare:
            cb = reg.compare.band(lk, cq)
            row["compare_cell"] = reg.compare.cell(lk, cq)
            row["compare_band"] = cb
            row["compare_acceptable"] = reg.compare.acceptable(cb)
        row["blocking"] = (band in reg.scheme.blocking and r.status == "open"
                           and not r.mitigation and not r.disposition)
        rows.append(row)
    rows.sort(key=lambda x: (-x["score"], x["id"]))
    counts = {b: sum(1 for x in rows if x["band"] == b) for b in reg.scheme.band_names()}
    return {"review": review, "scheme": reg.scheme.id, "rows": rows, "counts": counts,
            "sum_of_scores": sum(x["score"] for x in rows), "n": len(rows),
            "unacceptable": [x["id"] for x in rows if not x["acceptable"]],
            "blocking": [x["id"] for x in rows if x["blocking"]]}

