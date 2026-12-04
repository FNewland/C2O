"""Open items: review item discrepancies (RIDs), nonconformances (NCRs), deviations and waivers
(RFDs, RFWs) and actions, in one list with a type field (books/D2 Appendix D.2), plus the RID
closure model of D2 Chapter 9.

``c2o.review_pack.items/1``::

    items:
      - {id: RID-PDR-017, type: RID, review: PDR, severity: major, status: accepted-action,
         title: ..., reference: "PWR-BUD-01 §3.2", originator: ..., recommendation: ...,
         response: ..., actions: "power lead, 2024-09-30", closed_at: CDR, requirements: [SR-PWR-001]}
    tallies:                     # counts of a teaching data set that has no individual records
      - {type: RID, review: PDR, raised: 64, withdrawn: 5, rejected: 4, major: 8,
         closed_collocation: 21, to_board: 3}
      - {type: NCR, raised: 27, major: 5, closed: {QR: {major: 2, minor: 14}, AR: {major: 3, minor: 18}}}

An NCR log of tool T16 (``c2o.ait_kit.ncr_log/1``) is read as data: each record becomes an NCR
item (``ncr_no``, ``status``, ``classification``, ``title`` or ``description``, ``requirements``).

Statuses: ``open``, ``accepted-action`` and ``to-board`` are open; ``closed``,
``closed-collocation``, ``withdrawn`` and ``rejected`` are closed. With a review given, an item
raised after it is ignored and one whose ``closed_at`` is at or before it counts as closed.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .reviews import canonical, order_of

ITEMS_SCHEMA = "c2o.review_pack.items/1"
TYPES = ("RID", "NCR", "RFD", "RFW", "action")
OPEN = ("open", "accepted-action", "to-board")
CLOSED = ("closed", "closed-collocation", "withdrawn", "rejected")
ITEM_KEYS = {"id", "type", "title", "severity", "status", "review", "closed_at", "requirements",
             "originator", "reference", "recommendation", "endorsement", "response", "concurrence",
             "actions", "owner", "due", "disposition", "attachments", "note"}
TALLY_KEYS = {"type", "review", "raised", "withdrawn", "rejected", "major", "closed_collocation",
              "to_board", "closed", "note"}
FILE_KEYS = {"schema", "title", "source", "note", "kind", "basis", "items", "tallies"}


class ItemError(ValueError):
    pass


@dataclass
class Item:
    id: str
    type: str
    title: str = ""
    severity: str = "minor"
    status: str = "open"
    review: str = ""
    closed_at: str = ""
    requirements: list[str] = field(default_factory=list)
    fields: dict = field(default_factory=dict)
    source: str = ""

    def open_at(self, review: str | None) -> bool | None:
        """True/False open or closed at ``review``; None when raised after it."""
        if review is None:
            return self.status in OPEN
        o = order_of(review)
        if self.review and order_of(self.review) > o:
            return None
        if self.closed_at:
            return order_of(self.closed_at) > o
        return self.status in OPEN


@dataclass
class Tally:
    type: str
    raised: int
    review: str = ""
    withdrawn: int = 0
    rejected: int = 0
    major: int = 0
    closed_collocation: int = 0
    to_board: int = 0
    closed: dict = field(default_factory=dict)
    source: str = ""
    note: str = ""


@dataclass
class ItemSet:
    items: list[Item] = field(default_factory=list)
    tallies: list[Tally] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    assumed: list[str] = field(default_factory=list)


def _str_list(v) -> list[str]:
    if v is None or v == "":
        return []
    return [str(x) for x in (v if isinstance(v, list) else [v])]


def _from_ncr_log(doc: dict, path: Path) -> list[Item]:
    out = []
    for r in doc.get("ncrs") or []:
        st = str(r.get("status", "open")).lower()
        out.append(Item(id=str(r.get("ncr_no", "")), type="NCR",
                        title=str(r.get("title") or r.get("description") or ""),
                        severity=str(r.get("classification") or "minor").lower(),
                        status="closed" if st == "closed" else "open",
                        requirements=_str_list(r.get("requirements")), source=str(path),
                        fields={"disposition": str(r.get("disposition", "")),
                                "reference": str(r.get("procedure_no", ""))}))
    return out


def load_items(paths) -> ItemSet:
    """Read one or more item files (or ait_kit NCR logs) into one set; ids must be unique."""
    if isinstance(paths, (str, Path)):
        paths = [paths]
    out = ItemSet()
    seen = set()
    for p in paths:
        p = Path(p)
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        if not isinstance(doc, dict):
            raise ItemError(f"{p}: an item file is a mapping")
        out.sources.append(str(p))
        if doc.get("schema") == "c2o.ait_kit.ncr_log/1":
            new = _from_ncr_log(doc, p)
        elif doc.get("schema") == ITEMS_SCHEMA:
            bad = set(doc) - FILE_KEYS
            if bad:
                raise ItemError(f"{p}: unknown keys {sorted(bad)}")
            if doc.get("kind") == "assumed":
                out.assumed.append(f"{p.name}: {doc.get('basis', '[ASSUMPTION]')}")
            new = []
            for i, r in enumerate(doc.get("items") or []):
                w = f"{p}: items[{i}]"
                bad = set(r) - ITEM_KEYS
                if bad:
                    raise ItemError(f"{w}: unknown keys {sorted(bad)}")
                t = str(r.get("type", ""))
                if t not in TYPES:
                    raise ItemError(f"{w}: type must be one of {TYPES}")
                st = str(r.get("status", "open"))
                if st not in OPEN + CLOSED:
                    raise ItemError(f"{w}: status must be one of {OPEN + CLOSED}")
                sev = str(r.get("severity", "minor"))
                if sev not in ("major", "minor"):
                    raise ItemError(f"{w}: severity must be major or minor")
                rev = canonical(r["review"]) if r.get("review") else ""
                cat = canonical(r["closed_at"]) if r.get("closed_at") else ""
                extra = {k: str(r[k]) for k in r if k not in {"id", "type", "title", "severity", "status",
                                                             "review", "closed_at", "requirements"}}
                new.append(Item(id=str(r["id"]), type=t, title=str(r.get("title", "")), severity=sev,
                                status=st, review=rev, closed_at=cat,
                                requirements=_str_list(r.get("requirements")), fields=extra, source=str(p)))
            for i, r in enumerate(doc.get("tallies") or []):
                w = f"{p}: tallies[{i}]"
                bad = set(r) - TALLY_KEYS
                if bad:
                    raise ItemError(f"{w}: unknown keys {sorted(bad)}")
                if r.get("type") not in TYPES:
                    raise ItemError(f"{w}: type must be one of {TYPES}")
                closed = {canonical(k): {"major": int(v.get("major", 0)), "minor": int(v.get("minor", 0))}
                          for k, v in (r.get("closed") or {}).items()}
                out.tallies.append(Tally(type=r["type"], raised=int(r["raised"]),
                                         review=canonical(r["review"]) if r.get("review") else "",
                                         withdrawn=int(r.get("withdrawn", 0)), rejected=int(r.get("rejected", 0)),
                                         major=int(r.get("major", 0)),
                                         closed_collocation=int(r.get("closed_collocation", 0)),
                                         to_board=int(r.get("to_board", 0)), closed=closed, source=str(p),
                                         note=str(r.get("note", ""))))
        else:
            raise ItemError(f"{p}: schema must be {ITEMS_SCHEMA} or c2o.ait_kit.ncr_log/1")
        for it in new:
            if not it.id or it.id in seen:
                raise ItemError(f"{p}: missing or duplicate item id {it.id!r}")
            seen.add(it.id)
        out.items.extend(new)
    return out


def tally_summary(t: Tally, review: str | None = None) -> dict:
    """Derived counts of a tally (D2 Chapter 9, E9-2 for RIDs and E9-3 for NCRs)."""
    valid = t.raised - t.withdrawn - t.rejected
    d = {"type": t.type, "review": t.review, "raised": t.raised, "withdrawn": t.withdrawn,
         "rejected": t.rejected, "valid": valid, "major": t.major, "minor": valid - t.major,
         "closed_collocation": t.closed_collocation, "with_action": valid - t.closed_collocation,
         "to_board": t.to_board}
    if t.closed:
        d["open_by_review"] = {}
        for rv, c in sorted(t.closed.items(), key=lambda kv: order_of(kv[0])):
            d["open_by_review"][rv] = {"open": valid - c["major"] - c["minor"],
                                       "open_major": t.major - c["major"]}
        if review is not None:
            known = [rv for rv in t.closed if order_of(rv) <= order_of(review)]
            if known:
                rv = max(known, key=order_of)
                d["open_at_review"] = d["open_by_review"][rv]["open"]
                d["open_major_at_review"] = d["open_by_review"][rv]["open_major"]
                d["counted_at"] = rv
    return d


def summary(s: ItemSet, review: str | None = None) -> dict:
    """Per type: listed, open, open major and the open ids; the tallies' derived counts."""
    by = {}
    for t in TYPES:
        its = [(i, i.open_at(review)) for i in s.items if i.type == t]
        its = [(i, o) for i, o in its if o is not None]
        if not its:
            continue
        opn = [i for i, o in its if o]
        by[t] = {"listed": len(its), "open": len(opn), "open_major": sum(1 for i in opn if i.severity == "major"),
                 "open_ids": [i.id for i in opn]}
    return {"review": review, "by_type": by, "tallies": [tally_summary(t, review) for t in s.tallies],
            "assumed": list(s.assumed)}


def open_items(s: ItemSet, review: str | None = None, types=TYPES) -> list[Item]:
    return [i for i in s.items if i.type in types and i.open_at(review)]


# ------------------------------------------------------------------ RID closure model (D2 §9.2)
def expected_open(t: float, groups: list[tuple[int, float]]) -> float:
    """Expected actions still open after t (same unit as tau): sum N_i exp(-t / tau_i)."""
    return sum(n * math.exp(-t / tau) for n, tau in groups)


def time_to_close(fraction: float, groups: list[tuple[int, float]]) -> float:
    """Time by which the expected open count falls to (1 - fraction) of the initial count."""
    from scipy import optimize
    n0 = sum(n for n, _ in groups)
    target = (1.0 - fraction) * n0
    hi = 1.0
    while expected_open(hi, groups) > target:
        hi *= 2.0
    return float(optimize.brentq(lambda t: expected_open(t, groups) - target, 0.0, hi, xtol=1e-12))


def p_any_open(t: float, n: int, tau: float) -> float:
    """Probability that at least one of n actions (mean closure tau) is still open after t."""
    return 1.0 - (1.0 - math.exp(-t / tau)) ** n
