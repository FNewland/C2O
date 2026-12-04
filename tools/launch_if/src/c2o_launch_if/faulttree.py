"""Hazard paths as fault trees: minimal cut sets and inhibit counts.

A tree is written in YAML as nested gates over basic events::

    gates:
      bus: {or: [{and: [SWA, SWB, SWC]}, LIGHT]}
    top: {and: [bus, PA_SW]}

A string is a gate name if ``gates`` defines it, otherwise a basic event. Gates
are ``and``, ``or`` and ``k_of_n`` (``{k_of_n: [2, [A, B, C]]}``).

Two independent routes give the minimal cut sets:

* :func:`min_cut_sets` - top-down Boolean expansion with absorption (the MOCUS
  idea of NUREG-0492 Ch. VII): OR is a union of the children's cut lists, AND a
  cross product, then non-minimal sets are removed;
* :func:`min_cut_sets_exhaustive` - every subset of the events, smallest first,
  evaluated with the tree's own truth function (feasible to about 18 events).

The inhibit count of a hazard path is the order of its smallest cut set once the
events that may not be counted as inhibits (software commands, timers; CDS
2.3.7 as read in books/V2) are taken as already occurred. Fault tolerance is
the order minus one.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Any

GATES = ("and", "or", "k_of_n")
EXHAUSTIVE_MAX_EVENTS = 18


class TreeError(ValueError):
    pass


@dataclass
class FaultTree:
    top: Any
    gates: dict[str, Any] = field(default_factory=dict)
    name: str = ""

    @classmethod
    def from_dict(cls, d: dict, name: str = "") -> "FaultTree":
        if "top" not in d:
            raise TreeError(f"tree {name!r}: needs top")
        t = cls(d["top"], dict(d.get("gates") or {}), name)
        t._check()
        return t

    # ------------------------------------------------------------ structure
    def _check(self) -> None:
        def walk(node, stack):
            if isinstance(node, str):
                if node in self.gates:
                    if node in stack:
                        raise TreeError(f"tree {self.name!r}: gate {node!r} refers to itself")
                    walk(self.gates[node], stack | {node})
                return
            if not isinstance(node, dict) or len(node) != 1 or next(iter(node)) not in GATES:
                raise TreeError(f"tree {self.name!r}: a gate is one of {GATES}, not {node!r}")
            op, args = next(iter(node.items()))
            if op == "k_of_n":
                if not (isinstance(args, list) and len(args) == 2 and isinstance(args[0], int)
                        and isinstance(args[1], list) and 1 <= args[0] <= len(args[1])):
                    raise TreeError(f"tree {self.name!r}: k_of_n is [k, [children]]")
                kids = args[1]
            else:
                if not isinstance(args, list) or not args:
                    raise TreeError(f"tree {self.name!r}: {op} needs a list of children")
                kids = args
            for k in kids:
                walk(k, stack)
        walk(self.top, frozenset())

    def events(self) -> list[str]:
        out: list[str] = []

        def walk(node):
            if isinstance(node, str):
                if node in self.gates:
                    walk(self.gates[node])
                elif node not in out:
                    out.append(node)
                return
            op, args = next(iter(node.items()))
            for k in (args[1] if op == "k_of_n" else args):
                walk(k)
        walk(self.top)
        return out

    # ------------------------------------------------------------ truth function
    def occurs(self, failed: set[str] | frozenset[str]) -> bool:
        def ev(node) -> bool:
            if isinstance(node, str):
                return ev(self.gates[node]) if node in self.gates else node in failed
            op, args = next(iter(node.items()))
            if op == "and":
                return all(ev(k) for k in args)
            if op == "or":
                return any(ev(k) for k in args)
            k, kids = args
            return sum(ev(c) for c in kids) >= k
        return ev(self.top)

    # ------------------------------------------------------------ route 1: expansion
    def _expand(self, node, assumed: frozenset[str]) -> list[frozenset[str]]:
        if isinstance(node, str):
            if node in self.gates:
                return self._expand(self.gates[node], assumed)
            return [frozenset()] if node in assumed else [frozenset({node})]
        op, args = next(iter(node.items()))
        if op == "or":
            sets = [s for k in args for s in self._expand(k, assumed)]
            return minimise(sets)
        if op == "and":
            acc = [frozenset()]
            for k in args:
                acc = minimise([a | b for a in acc for b in self._expand(k, assumed)])
            return acc
        k, kids = args
        out: list[frozenset[str]] = []
        for combo in itertools.combinations(kids, k):
            out += self._expand({"and": list(combo)}, assumed)
        return minimise(out)


def minimise(sets: list[frozenset[str]]) -> list[frozenset[str]]:
    """Remove duplicates and supersets (Boolean absorption)."""
    uniq = sorted(set(sets), key=lambda s: (len(s), sorted(s)))
    out: list[frozenset[str]] = []
    for s in uniq:
        if not any(o <= s for o in out):
            out.append(s)
    return out


def min_cut_sets(tree: FaultTree, assumed: set[str] | None = None) -> list[frozenset[str]]:
    """Minimal cut sets by Boolean expansion. ``assumed`` events are taken as occurred."""
    return tree._expand(tree.top, frozenset(assumed or ()))


def min_cut_sets_exhaustive(tree: FaultTree, assumed: set[str] | None = None) -> list[frozenset[str]]:
    """Second route: all subsets of the free events, smallest first, kept if the top
    event occurs and no smaller cut set is inside them."""
    assumed = frozenset(assumed or ())
    ev = [e for e in tree.events() if e not in assumed]
    if len(ev) > EXHAUSTIVE_MAX_EVENTS:
        raise TreeError(f"{len(ev)} events: exhaustive search limited to {EXHAUSTIVE_MAX_EVENTS}")
    if tree.occurs(assumed):
        return [frozenset()]
    cuts: list[frozenset[str]] = []
    for k in range(1, len(ev) + 1):
        for combo in itertools.combinations(ev, k):
            s = frozenset(combo)
            if any(c <= s for c in cuts):
                continue
            if tree.occurs(s | assumed):
                cuts.append(s)
    return sorted(cuts, key=lambda s: (len(s), sorted(s)))


@dataclass
class PathResult:
    name: str
    events: list[str]
    not_credited: list[str]
    cut_sets: list[list[str]]                 # all events as failures
    min_order: int
    counted_cut_sets: list[list[str]]         # not-credited events taken as occurred
    inhibit_count: int
    fault_tolerance: int

    def as_dict(self) -> dict:
        return dict(self.__dict__)


def _order(cuts: list[frozenset[str]]) -> int:
    return min((len(c) for c in cuts), default=0)


def analyse(tree: FaultTree, not_credited: list[str] | None = None) -> PathResult:
    """Cut sets with every event counted, and the inhibit count with ``not_credited``
    events (software commands, timers) taken as already occurred."""
    nc = list(not_credited or [])
    unknown = set(nc) - set(tree.events())
    if unknown:
        raise TreeError(f"tree {tree.name!r}: not_credited names unknown events {sorted(unknown)}")
    cuts = min_cut_sets(tree)
    counted = min_cut_sets(tree, set(nc))
    n = _order(counted)
    return PathResult(tree.name, tree.events(), nc, [sorted(c) for c in cuts], _order(cuts),
                      [sorted(c) for c in counted], n, n - 1)
