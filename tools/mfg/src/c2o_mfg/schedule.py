"""Working-day calendar and critical-path method (CPM).

The AIT flow of V1 Chapter 4 (Table 4.3, 21 activities, durations in working
days) is the demand side of the procurement plan: an item is needed on the
first day of the activity that installs it. The plan is anchored on a programme
milestone (D2 X-07, for example the acceptance review) and laid back from it.

Routes: the CPM forward/backward pass gives durations and float; a longest-path
enumeration over every start-to-finish path is the independent check used in the
tests (as in V1 ``ch04_ait_schedule.py``).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, timedelta

from .io import SchemaError, check_keys
from .quantities import as_date


# ------------------------------------------------------------------ calendar
@dataclass
class Calendar:
    workdays: tuple[int, ...] = (0, 1, 2, 3, 4)       # Monday = 0
    holidays: frozenset[date] = frozenset()

    def is_workday(self, d: date) -> bool:
        return d.weekday() in self.workdays and d not in self.holidays

    def add(self, d: date, n: int) -> date:
        """The date n working days after d (n < 0: before). add(d, 0) = d."""
        step = 1 if n >= 0 else -1
        k = abs(int(n))
        while k:
            d += timedelta(days=step)
            if self.is_workday(d):
                k -= 1
        return d

    def between(self, a: date, b: date) -> int:
        """Working days in (a, b] (negative if b < a)."""
        if b < a:
            return -self.between(b, a)
        n, d = 0, a
        while d < b:
            d += timedelta(days=1)
            n += self.is_workday(d)
        return n

    def roll_back(self, d: date) -> date:
        while not self.is_workday(d):
            d -= timedelta(days=1)
        return d

    @classmethod
    def parse(cls, spec: dict | None, where: str = "calendar") -> "Calendar":
        spec = spec or {}
        check_keys(spec, {"workdays", "holidays", "note"}, where)
        names = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
        wd = tuple(names.index(str(x).lower()[:3]) for x in spec.get("workdays", names[:5]))
        hol = frozenset(as_date(h, f"{where}.holidays") for h in spec.get("holidays") or [])
        return cls(wd, hol)


# ------------------------------------------------------------------ CPM
@dataclass
class Activity:
    id: str
    name: str
    duration: float
    pred: list[str] = field(default_factory=list)
    resource: str = ""


@dataclass
class Cpm:
    T: float
    es: dict[str, float]
    ef: dict[str, float]
    ls: dict[str, float]
    lf: dict[str, float]
    tf: dict[str, float]
    critical: list[str]


def topo(acts: list[Activity]) -> list[Activity]:
    ids = {a.id for a in acts}
    for a in acts:
        for p in a.pred:
            if p not in ids:
                raise SchemaError(f"activity {a.id}: unknown predecessor {p}")
    done: list[Activity] = []
    left = list(acts)
    while left:
        ready = [a for a in left if all(p in {d.id for d in done} for p in a.pred)]
        if not ready:
            raise SchemaError("activity network has a cycle: " + ", ".join(a.id for a in left))
        done.append(ready[0])
        left.remove(ready[0])
    return done


def cpm(acts: list[Activity]) -> Cpm:
    order = topo(acts)
    d = {a.id: a.duration for a in order}
    es, ef = {}, {}
    for a in order:
        es[a.id] = max((ef[p] for p in a.pred), default=0.0)
        ef[a.id] = es[a.id] + d[a.id]
    T = max(ef.values())
    succ = {a.id: [b.id for b in order if a.id in b.pred] for a in order}
    ls, lf = {}, {}
    for a in reversed(order):
        lf[a.id] = min((ls[s] for s in succ[a.id]), default=T)
        ls[a.id] = lf[a.id] - d[a.id]
    tf = {i: ls[i] - es[i] for i in d}
    crit = [a.id for a in order if abs(tf[a.id]) < 1e-9]
    return Cpm(T, es, ef, ls, lf, tf, crit)


def longest_path(acts: list[Activity]) -> tuple[float, list[str]]:
    """Independent route: enumerate every start-to-finish path."""
    d = {a.id: a.duration for a in acts}
    pred = {a.id: a.pred for a in acts}
    succ = {i: [j for j in d if i in pred[j]] for i in d}
    best = (-math.inf, [])

    def walk(i, length, path):
        nonlocal best
        length += d[i]
        path = path + [i]
        if not succ[i]:
            if length > best[0]:
                best = (length, path)
            return
        for s in succ[i]:
            walk(s, length, path)
    for s in [i for i in d if not pred[i]]:
        walk(s, 0.0, [])
    return best


def parse_activities(items, where: str) -> list[Activity]:
    out = []
    for i, a in enumerate(items or []):
        w = f"{where}[{i}]"
        check_keys(a, {"id", "name", "d", "duration", "pred", "resource", "pert", "note"}, w, ("id",))
        if "pert" in a:
            o, m, p = (float(x) for x in a["pert"])
            dur = (o + 4 * m + p) / 6.0
        else:
            dur = a.get("d", a.get("duration"))
            if dur is None:
                raise SchemaError(f"{w}: give d (working days) or pert [o, m, p]")
            dur = float(dur)
        out.append(Activity(str(a["id"]), str(a.get("name", a["id"])), dur, [str(x) for x in a.get("pred") or []],
                            str(a.get("resource", "") or "")))
    return out


@dataclass
class Plan:
    """An activity network laid on the calendar so that it ends ``margin`` working
    days before the anchor milestone."""
    acts: list[Activity]
    cpm: Cpm
    start: date
    finish: date
    anchor: str
    anchor_date: date
    margin_wd: int
    cal: Calendar

    def start_of(self, act_id: str) -> date:
        return self.cal.add(self.start, int(math.ceil(self.cpm.es[act_id] - 1e-9)))

    def finish_of(self, act_id: str) -> date:
        return self.cal.add(self.start, int(math.ceil(self.cpm.ef[act_id] - 1e-9)))


def lay_back(acts: list[Activity], anchor: str, anchor_date: date, cal: Calendar, margin_pct: float = 0.0,
             margin_wd: int | None = None) -> Plan:
    c = cpm(acts)
    m = int(margin_wd if margin_wd is not None else math.ceil(c.T * margin_pct / 100.0))
    finish = cal.add(cal.roll_back(anchor_date), -m)
    start = cal.add(finish, -int(math.ceil(c.T - 1e-9)))
    return Plan(acts, c, start, finish, anchor, anchor_date, m, cal)
