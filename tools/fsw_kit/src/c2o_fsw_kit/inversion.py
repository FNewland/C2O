"""Priority inversion: jobs that share mutexes, simulated exactly under three
protocols.

* ``none``: a job that holds a mutex keeps its own priority, so a medium-priority
  job that needs no mutex can delay a high-priority job without bound (the Mars
  Pathfinder pattern).
* ``pip``: priority inheritance. The holder of a mutex runs at the highest
  priority of the jobs it blocks (transitively).
* ``ipcp``: immediate priority ceiling. On locking, the holder runs at the
  ceiling of the mutex (the highest base priority of its users).

A job is a release time, a base priority (larger is more urgent), an optional
deadline and a list of segments, each ``("cpu", d)`` or ``("cs", mutex, d)``.
Time is exact (:class:`fractions.Fraction`; floats rounded to 1 ns). The
scheduler is event driven: it re-decides at every release, segment end and
completion. Ties between equal effective priorities go to the job with the
higher base priority, then to the one listed first, which is how S7's
``ch03_inversion.py`` breaks them.

Independent check (tests): with ``pip`` or ``ipcp`` the response of the
highest-priority job equals its own demand plus the remaining critical section
of the lower-priority job that holds the mutex when it arrives, and no
medium-priority demand appears in it; :func:`c2o_fsw_kit.sched.blocking_terms`
bounds it from above.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Sequence

from .sched import frac

PROTOCOLS = ("none", "pip", "ipcp")


class InversionError(ValueError):
    pass


@dataclass
class Job:
    name: str
    priority: int
    release: float
    segments: list[tuple]
    deadline: float | None = None    # relative to the release

    def demand(self) -> float:
        return float(sum((frac(s[-1]) for s in self.segments), Fraction(0)))


@dataclass
class InversionResult:
    protocol: str
    response: dict[str, float]
    finish: dict[str, float]
    deadline_met: dict[str, bool | None]
    segments: list[tuple[float, float, str, str | None]] = field(default_factory=list)
    blocked_time: dict[str, float] = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"protocol": self.protocol, "response": self.response, "finish": self.finish,
                "deadline_met": self.deadline_met, "blocked_time": self.blocked_time,
                "segments": [list(s) for s in self.segments]}


def _check(jobs: Sequence[Job]) -> None:
    names = [j.name for j in jobs]
    if len(set(names)) != len(names):
        raise InversionError("job names must be unique")
    for j in jobs:
        if not j.segments:
            raise InversionError(f"{j.name}: no segments")
        for s in j.segments:
            if not ((s[0] == "cpu" and len(s) == 2) or (s[0] == "cs" and len(s) == 3)):
                raise InversionError(f"{j.name}: segment {s!r} must be ('cpu', d) or ('cs', mutex, d)")
            if frac(s[-1]) <= 0:
                raise InversionError(f"{j.name}: segment durations must be > 0")


def simulate_jobs(jobs: Sequence[Job], protocol: str = "pip", limit: float = 1.0e6) -> InversionResult:
    if protocol not in PROTOCOLS:
        raise InversionError(f"protocol must be one of {PROTOCOLS}")
    _check(jobs)
    n = len(jobs)
    rel = [frac(j.release) for j in jobs]
    seg_i = [0] * n
    left = [frac(j.segments[0][-1]) for j in jobs]
    done: list[Fraction | None] = [None] * n
    owner: dict[str, int] = {}
    ceiling: dict[str, int] = {}
    for k, j in enumerate(jobs):
        for s in j.segments:
            if s[0] == "cs":
                ceiling[s[1]] = max(ceiling.get(s[1], -10 ** 9), j.priority)
    blocked_t = [Fraction(0)] * n
    segs: list[tuple[Fraction, Fraction, str, str | None]] = []
    now = Fraction(0)
    LIM = frac(limit)

    def cur(k):
        return jobs[k].segments[seg_i[k]]

    def wants(k):
        s = cur(k)
        return s[1] if s[0] == "cs" else None

    def holds(k):
        return [m for m, o in owner.items() if o == k]

    def blocked(k):
        m = wants(k)
        return m is not None and owner.get(m) not in (None, k)

    def eff(k, active):
        p = jobs[k].priority
        if protocol == "ipcp":
            for m in holds(k):
                p = max(p, ceiling[m])
        elif protocol == "pip":
            # inherit from every active job blocked (directly or through a chain) on a mutex k holds
            seen = set()
            stack = [k]
            while stack:
                h = stack.pop()
                for b in active:
                    if b in seen or b == h or not blocked(b):
                        continue
                    if owner.get(wants(b)) == h:
                        seen.add(b)
                        p = max(p, jobs[b].priority)
                        stack.append(b)
        return p

    while any(d is None for d in done):
        if now > LIM:
            raise InversionError("simulation passed its time limit")
        active = [k for k in range(n) if done[k] is None and rel[k] <= now]
        ready = [k for k in active if not blocked(k)]
        future = [rel[k] for k in range(n) if done[k] is None and rel[k] > now]
        if not ready:
            if not future:
                raise InversionError("deadlock: every active job is blocked")
            now = min(future)
            continue
        k = max(ready, key=lambda x: (eff(x, active), jobs[x].priority, -x))
        m = wants(k)
        if m is not None and m not in owner:
            owner[m] = k
        end = now + left[k]
        if future and min(future) < end:
            end = min(future)
        dt = end - now
        for b in active:
            if b != k and blocked(b):
                blocked_t[b] += dt
        label = cur(k)[1] if cur(k)[0] == "cs" else None
        if segs and segs[-1][2] == jobs[k].name and segs[-1][3] == label and segs[-1][1] == now:
            segs[-1] = (segs[-1][0], end, jobs[k].name, label)
        else:
            segs.append((now, end, jobs[k].name, label))
        left[k] -= dt
        now = end
        if left[k] == 0:
            if cur(k)[0] == "cs":
                owner.pop(cur(k)[1], None)
            seg_i[k] += 1
            if seg_i[k] == len(jobs[k].segments):
                done[k] = now
            else:
                left[k] = frac(cur(k)[-1])
    resp = {j.name: float(done[k] - rel[k]) for k, j in enumerate(jobs)}
    met = {j.name: (None if j.deadline is None else resp[j.name] <= float(j.deadline) + 1e-12)
           for j in jobs}
    return InversionResult(protocol, resp, {j.name: float(done[k]) for k, j in enumerate(jobs)}, met,
                           [(float(a), float(b), s, m) for a, b, s, m in segs],
                           {j.name: float(blocked_t[k]) for k, j in enumerate(jobs)})


def compare(jobs: Sequence[Job], protocols: Sequence[str] = PROTOCOLS) -> dict[str, InversionResult]:
    return {p: simulate_jobs(jobs, p) for p in protocols}
