"""Static fault trees: minimal cut sets, top-event probability, importance.

A tree is a set of gates (``and``, ``or``, ``vote`` k-of-m) over basic events with
probabilities ``q`` (unavailability or unreliability at the mission time). Gates may share
inputs (repeated events).

* Minimal cut sets: top-down expansion (MOCUS) with absorption; a vote gate expands into the
  OR of the ANDs of its k-subsets.
* Exact top-event probability: bottom-up evaluation, exact when no event repeats; with
  repeated events, Shannon decomposition over them (2^m states, m = number of repeated
  events). An independent route, enumeration of all 2^N event states against the cut sets,
  is in the tests.
* Approximations: rare-event sum of cut-set products (an upper bound) and the min-cut upper
  bound 1 - prod(1 - Q_cut).
* Importance per basic event: Birnbaum Q(q=1) - Q(q=0); Fussell-Vesely by risk reduction
  (Q - Q(q=0)) / Q, and by the rare-event numerator (sum of the cut sets containing the
  event) / Q, which is the form D4 Chapter 6 prints; risk achievement worth Q(q=1)/Q.

:func:`from_rbd` turns a block diagram into the equivalent static tree (unit failures as
basic events at time t, cold spares treated as hot, a switching event for coverage < 1, a
common-cause event for beta > 0), so the RBD and the fault tree of the same structure can be
compared (TOOL_MAP T13).
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field

from . import life as L
from .rbd import Block, R as rbd_R

GATE_TYPES = ("and", "or", "vote")


class FTAError(ValueError):
    pass


@dataclass
class Gate:
    type: str
    inputs: list[str]
    k: int = 1


@dataclass
class FaultTree:
    gates: dict[str, Gate]
    q: dict[str, float]                       # basic-event probabilities
    top: str = "TOP"
    sources: dict[str, str] = field(default_factory=dict)

    def check(self) -> None:
        if self.top not in self.gates:
            raise FTAError(f"top gate {self.top!r} is not defined")
        for g, gate in self.gates.items():
            if gate.type not in GATE_TYPES:
                raise FTAError(f"gate {g}: type must be one of {GATE_TYPES}")
            if gate.type == "vote" and not 1 <= gate.k <= len(gate.inputs):
                raise FTAError(f"gate {g}: need 1 <= k <= number of inputs")
            for x in gate.inputs:
                if x not in self.gates and x not in self.q:
                    raise FTAError(f"gate {g}: input {x!r} is neither a gate nor a basic event")
        for e, v in self.q.items():
            if not 0.0 <= v <= 1.0:
                raise FTAError(f"event {e}: probability {v} outside [0, 1]")
        # cycles
        seen: set[str] = set()

        def visit(n, stack):
            if n in stack:
                raise FTAError(f"cycle through gate {n}")
            if n in seen or n not in self.gates:
                return
            for x in self.gates[n].inputs:
                visit(x, stack | {n})
            seen.add(n)
        visit(self.top, frozenset())

    @property
    def events(self) -> list[str]:
        used: list[str] = []

        def visit(n):
            if n in self.gates:
                for x in self.gates[n].inputs:
                    visit(x)
            elif n not in used:
                used.append(n)
        visit(self.top)
        return used

    def repeated_events(self) -> list[str]:
        """Basic events reached by more than one path from the top."""
        count: dict[str, int] = {}

        def visit(n):
            if n in self.gates:
                for x in self.gates[n].inputs:
                    visit(x)
            else:
                count[n] = count.get(n, 0) + 1
        visit(self.top)
        return sorted(e for e, c in count.items() if c > 1)


# ------------------------------------------------------------------ cut sets
def cut_sets(tree: FaultTree, node: str | None = None) -> list[frozenset]:
    node = node or tree.top
    memo: dict[str, list[frozenset]] = {}

    def expand(n):
        if n not in tree.gates:
            return [frozenset([n])]
        if n in memo:
            return memo[n]
        g = tree.gates[n]
        kids = [expand(x) for x in g.inputs]
        if g.type == "or":
            out = [c for s in kids for c in s]
        elif g.type == "and":
            out = _and(kids)
        else:
            out = []
            for combo in itertools.combinations(range(len(kids)), g.k):
                out += _and([kids[i] for i in combo])
        memo[n] = minimise(out)
        return memo[n]
    return minimise(expand(node))


def _and(kids: list[list[frozenset]]) -> list[frozenset]:
    out = [frozenset()]
    for s in kids:
        out = minimise([a | b for a in out for b in s])
    return out


def minimise(cuts) -> list[frozenset]:
    cuts = sorted(set(cuts), key=lambda c: (len(c), sorted(c)))
    keep: list[frozenset] = []
    for c in cuts:
        if not any(k <= c for k in keep):
            keep.append(c)
    return keep


# ------------------------------------------------------------------ quantification
def _bottom_up(tree: FaultTree, q: dict[str, float]) -> float:
    memo: dict[str, float] = {}

    def p(n):
        if n not in tree.gates:
            return q[n]
        if n in memo:
            return memo[n]
        g = tree.gates[n]
        ps = [p(x) for x in g.inputs]
        if g.type == "and":
            v = math.prod(ps)
        elif g.type == "or":
            v = 1.0 - math.prod(1.0 - x for x in ps)
        else:
            v = L.r_k_of_n_general(ps, g.k)       # P(at least k of the inputs occur)
        memo[n] = v
        return v
    return p(tree.top)


def top_exact(tree: FaultTree, q: dict[str, float] | None = None, max_repeated: int = 22) -> float:
    """Exact top-event probability (independent basic events)."""
    q = dict(tree.q if q is None else q)
    rep = tree.repeated_events()
    if len(rep) > max_repeated:
        raise FTAError(f"{len(rep)} repeated events: Shannon decomposition over 2^{len(rep)} states refused")
    if not rep:
        return _bottom_up(tree, q)
    total = 0.0
    for bits in itertools.product((0, 1), repeat=len(rep)):
        w = 1.0
        qq = dict(q)
        for e, bit in zip(rep, bits):
            w *= q[e] if bit else 1.0 - q[e]
            qq[e] = float(bit)
        if w:
            total += w * _bottom_up(tree, qq)
    return total


def rare_event(cuts, q) -> float:
    return sum(math.prod(q[e] for e in c) for c in cuts)


def mcub(cuts, q) -> float:
    return 1.0 - math.prod(1.0 - math.prod(q[e] for e in c) for c in cuts)


def enumerate_exact(cuts, q) -> float:
    """Exact probability of the union of cut sets by enumerating all event states (2^N).
    Used as the independent route in the tests; refuses N > 22."""
    ev = sorted({e for c in cuts for e in c})
    if len(ev) > 22:
        raise FTAError("enumeration refused above 22 events")
    idx = {e: i for i, e in enumerate(ev)}
    masks = [sum(1 << idx[e] for e in c) for c in cuts]
    tot = 0.0
    for state in range(1 << len(ev)):
        if any(state & m == m for m in masks):
            p = 1.0
            for e, i in idx.items():
                p *= q[e] if state >> i & 1 else 1.0 - q[e]
            tot += p
    return tot


def importance(tree: FaultTree, cuts=None) -> list[dict]:
    cuts = cuts if cuts is not None else cut_sets(tree)
    Q = top_exact(tree)
    out = []
    for e in tree.events:
        q1 = top_exact(tree, {**tree.q, e: 1.0})
        q0 = top_exact(tree, {**tree.q, e: 0.0})
        num = sum(math.prod(tree.q[x] for x in c) for c in cuts if e in c)
        out.append({"event": e, "q": tree.q[e], "birnbaum": q1 - q0,
                    "fv": (Q - q0) / Q if Q else 0.0, "fv_rare": num / Q if Q else 0.0,
                    "raw": q1 / Q if Q else math.inf, "rrw": Q / q0 if q0 else math.inf})
    return out


def analyse(tree: FaultTree) -> dict:
    tree.check()
    cuts = cut_sets(tree)
    Q = top_exact(tree)
    return {"cut_sets": [sorted(c) for c in cuts], "order": {n: sum(1 for c in cuts if len(c) == n)
                                                            for n in sorted({len(c) for c in cuts})},
            "exact": Q, "rare_event": rare_event(cuts, tree.q), "mcub": mcub(cuts, tree.q),
            "repeated_events": tree.repeated_events(), "importance": importance(tree, cuts)}


# ------------------------------------------------------------------ from an RBD
def from_rbd(root: Block, t: float) -> FaultTree:
    """Static fault tree of the failure of ``root`` at time ``t``."""
    gates: dict[str, Gate] = {}
    q: dict[str, float] = {}
    src: dict[str, str] = {}

    def ev(name: str, p: float, s: str) -> str:
        if name in q or name in gates:
            raise FTAError(f"duplicate event name {name!r}")
        q[name] = min(max(p, 0.0), 1.0)
        src[name] = s
        return name

    def g(name: str, typ: str, inputs: list[str], k: int = 1) -> str:
        if len(inputs) == 1 and typ != "vote":
            return inputs[0]
        gates[name] = Gate(typ, inputs, k)
        return name

    def visit(b: Block) -> str:
        if b.kind == "unit":
            return ev(b.name, 1.0 - rbd_R(b, t), b.source)
        if not b.identical:
            kids = [visit(c) for c in b.children]
            if b.kind == "series":
                return g(f"G:{b.name}", "or", kids)
            if b.kind == "parallel":
                return g(f"G:{b.name}", "and", kids)
            return g(f"G:{b.name}", "vote", kids, len(kids) - b.k + 1)
        lam = b.effective_life().lam if b.life.is_exponential else None
        if b.beta:
            q_unit = 1.0 - b.one_shot * math.exp(-(1.0 - b.beta) * lam * t)
        elif b.kind == "standby":
            q_unit = 1.0 - math.exp(-lam * t)
        else:
            q_unit = 1.0 - b.one_shot * b.effective_life().R(t)
        units = [ev(f"{b.name}#{i + 1}", q_unit, b.source) for i in range(b.n)]
        if b.kind == "standby":
            if b.coverage < 1.0:
                sw = ev(f"{b.name}:switch", 1.0 - b.coverage, "switching coverage")
                inner = g(f"G:{b.name}", "and", [units[0], g(f"G:{b.name}:spare", "or", units[1:] + [sw])])
            else:
                inner = g(f"G:{b.name}", "and", units)
        else:
            k = {"series": b.n, "parallel": 1}.get(b.kind, b.k)
            m = b.n - k + 1                       # failures that fail the group
            typ = "and" if m == b.n else ("or" if m == 1 else "vote")
            inner = g(f"G:{b.name}", typ, units, m)
        if b.beta:
            c = ev(f"{b.name}:CCF", 1.0 - math.exp(-b.beta * lam * t), f"beta {b.beta:g}")
            return g(f"G:{b.name}:ccf", "or", [c, inner])
        return inner

    top = visit(root)
    if top not in gates:                  # a single basic event
        gates["TOP"] = Gate("or", [top])
        top = "TOP"
    return FaultTree(gates, q, top, src)
