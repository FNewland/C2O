"""Structure, coverage and TBD/TBC checks on a requirement set (D2 Appendix B.3, Chapter 2).

Definitions (D2 §2 and D1 §5.4.3):

* **upward coverage**: share of the requirements below mission level that have at least one
  parent; the ones without are *orphans*;
* **downward coverage**: share of the requirements at the levels that are expected to have
  children (by default mission and system) that have at least one child; the ones without
  are *widows* (childless);
* **method coverage**: share with at least one verification method; **verification coverage**
  adds a planned closure stage (``closes_at``);
* the parent graph must have unique identifiers, existing parents and no cycles.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .model import LEVELS, STAGES, Requirement

DEFAULT_EXPECT_CHILDREN = ("mission", "system")


@dataclass
class Structure:
    n: int
    by_level: dict[str, int]
    duplicates: list[str]
    missing_parents: list[tuple[str, str]]
    cycles: list[list[str]]
    orphans: list[str]
    widows: list[str]
    no_method: list[str]
    no_stage: list[str]
    upward_pct: float
    downward_pct: float
    method_pct: float
    verification_pct: float
    children: dict[str, list[str]] = field(default_factory=dict)
    matrix: dict[tuple[str, str], int] = field(default_factory=dict)
    expect_children: tuple[str, ...] = DEFAULT_EXPECT_CHILDREN

    @property
    def errors(self) -> list[str]:
        """Structural errors that fail ``c2o-se_trace check`` (exit status 1)."""
        out = [f"duplicate identifier {d}" for d in self.duplicates]
        out += [f"{c}: parent {p} does not exist" for c, p in self.missing_parents]
        out += ["cycle " + " -> ".join(c) for c in self.cycles]
        return out


def _pct(good: int, total: int) -> float:
    return 100.0 * good / total if total else 100.0


def children_map(reqs: list[Requirement]) -> dict[str, list[str]]:
    ids = {r.id for r in reqs}
    ch: dict[str, list[str]] = {r.id: [] for r in reqs}
    for r in reqs:
        for p in r.parent:
            if p in ids:
                ch[p].append(r.id)
    return ch


def find_cycles(reqs: list[Requirement]) -> list[list[str]]:
    """Cycles in the parent graph (each reported once, as the path that closes it)."""
    parents: dict[str, list[str]] = {}
    for r in reqs:                       # duplicates (reported separately) merge their parents
        parents.setdefault(r.id, []).extend(p for p in r.parent if p not in parents[r.id])
    WHITE, GREY, BLACK = 0, 1, 2
    colour = {k: WHITE for k in parents}
    out: list[list[str]] = []
    seen: set[frozenset] = set()

    def visit(n: str, path: list[str]) -> None:
        colour[n] = GREY
        path.append(n)
        for p in parents.get(n, []):
            if p not in colour:
                continue
            if colour[p] == GREY:
                cyc = path[path.index(p):] + [p]
                key = frozenset(cyc)
                if key not in seen:
                    seen.add(key)
                    out.append(cyc)
            elif colour[p] == WHITE:
                visit(p, path)
        path.pop()
        colour[n] = BLACK

    for k in parents:
        if colour[k] == WHITE:
            visit(k, [])
    return out


def structure(reqs: list[Requirement], expect_children=DEFAULT_EXPECT_CHILDREN) -> Structure:
    ids = [r.id for r in reqs]
    cnt = Counter(ids)
    dup = sorted(k for k, v in cnt.items() if v > 1)
    idset = set(ids)
    missing = [(r.id, p) for r in reqs for p in r.parent if p not in idset]
    ch = children_map(reqs)
    below = [r for r in reqs if r.level != "mission"]
    orphans = [r.id for r in below if not any(p in idset for p in r.parent)]
    upper = [r for r in reqs if r.level in tuple(expect_children)]
    widows = [r.id for r in upper if not ch[r.id]]
    no_method = [r.id for r in reqs if not r.method]
    no_stage = [r.id for r in reqs if not r.closes_at]
    verified = [r for r in reqs if r.method and r.closes_at]
    mat: dict[tuple[str, str], int] = {}
    for r in reqs:
        for m in (r.method or ["-"]):
            mat[(r.code, m)] = mat.get((r.code, m), 0) + 1
    by_level = {lv: sum(1 for r in reqs if r.level == lv) for lv in LEVELS}
    by_level = {k: v for k, v in by_level.items() if v}
    return Structure(n=len(reqs), by_level=by_level, duplicates=dup, missing_parents=missing,
                     cycles=find_cycles(reqs), orphans=orphans, widows=widows, no_method=no_method,
                     no_stage=no_stage, upward_pct=_pct(len(below) - len(orphans), len(below)),
                     downward_pct=_pct(len(upper) - len(widows), len(upper)),
                     method_pct=_pct(len(reqs) - len(no_method), len(reqs)),
                     verification_pct=_pct(len(verified), len(reqs)), children=ch, matrix=mat,
                     expect_children=tuple(expect_children))


def impact(rid: str, children: dict[str, list[str]]) -> list[str]:
    """Every requirement below ``rid`` (the set a change to ``rid`` must be checked against)."""
    seen: set[str] = set()
    stack = [rid]
    while stack:
        for c in children.get(stack.pop(), []):
            if c not in seen:
                seen.add(c)
                stack.append(c)
    return sorted(seen)


def tbx_register(reqs: list[Requirement], reviews=("SRR", "PDR", "CDR")) -> dict:
    """Open TBD/TBC items and the count still open at each review (the burn-down).

    An item counts as open at review ``r`` unless it closed at ``r`` or earlier.
    """
    order = {s: i for i, s in enumerate(STAGES)}
    items = [(r.id, t) for r in reqs for t in r.tbx]
    burn = {}
    for rev in reviews:
        burn[rev] = sum(1 for _, t in items
                        if not t.closed_at or t.closed_at == "OPEN" or order[t.closed_at] > order[rev])
    return {"items": [{"id": rid, "kind": t.kind, "field": t.field, "due": t.due,
                       "closed_at": t.closed_at or "open"} for rid, t in items],
            "n": len(items), "by_kind": dict(Counter(t.kind for _, t in items)), "open_at": burn}


def rtm_rows(reqs: list[Requirement]) -> list[dict]:
    """Requirements traceability matrix: one row per requirement, parent <-> child <-> verification
    (ECSS-E-ST-10C Rev.1 Annex N content)."""
    ch = children_map(reqs)
    return [{"id": r.id, "level": r.level, "parents": list(r.parent), "children": ch[r.id],
             "method": list(r.method), "verification_level": r.verification_level,
             "closes_at": r.closes_at, "status": r.status, "owner": r.owner,
             "traces": [t.key or t.number or ("derive" if t.derive else "") or ("manual" if t.manual else "")
                        or ",".join(t.keys) for t in r.config]} for r in reqs]
