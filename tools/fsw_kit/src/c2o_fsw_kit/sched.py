"""Fixed-priority schedulability: utilisation tests, exact response-time analysis,
blocking terms, sensitivity, and an exact event-driven simulator as second route.

Times are SI seconds at the interface (floats). Inside, every time is a
:class:`fractions.Fraction` (floats are rounded to the nearest nanosecond first), so
``ceil(R / T)`` never suffers from binary rounding: a response time that equals a
multiple of a period is exact.

Methods
  * Liu and Layland (1973) utilisation bound ``U <= n (2^(1/n) - 1)``, sufficient test.
  * Hyperbolic bound of Bini, Buttazzo and Buttazzo (2003) ``prod(U_i + 1) <= 2``.
  * Response-time analysis of Joseph and Pandya (1986) / Audsley et al. (1993):
    ``R = C + B + sum_{j in hp(i)} ceil(R / T_j) C_j`` iterated from ``R0 = C + B``.
    Deadlines must not exceed periods (no busy-period analysis for D > T).
  * Blocking terms under the immediate priority ceiling protocol (IPCP/PCP: one
    critical section of a lower-priority task) and the priority inheritance
    protocol (PIP: the Sha, Rajkumar and Lehoczky 1990 bound).
  * Breakdown utilisation and the largest WCET of one task, both exactly from the
    scheduling points of Lehoczky, Sha and Ding (1989).
  * :func:`simulate`: pre-emptive fixed-priority schedule over a horizon (default
    one hyperperiod from a synchronous release, the critical instant), exact in
    rational time. It is the independent route for the response times.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from fractions import Fraction
from functools import reduce
from typing import Iterable, Sequence

NS = 10 ** 9


def frac(x) -> Fraction:
    """Exact rational from an int, Fraction or float (floats rounded to 1 ns)."""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    return Fraction(round(float(x) * NS), NS)


class SchedError(ValueError):
    pass


@dataclass
class Task:
    """A periodic (or sporadic, minimum inter-arrival ``period``) task.

    ``priority``: larger is more urgent; ``None`` lets :func:`order_tasks` assign
    rate-monotonic (or deadline-monotonic) priorities. ``blocking``: the blocking
    term B in seconds (or computed by :func:`blocking_terms`).
    """
    name: str
    period: float
    wcet: float
    deadline: float | None = None
    priority: int | None = None
    blocking: float = 0.0
    offset: float = 0.0

    def __post_init__(self):
        if self.period <= 0 or self.wcet < 0:
            raise SchedError(f"{self.name}: period must be > 0 and WCET >= 0")
        if self.deadline is None:
            self.deadline = self.period

    @property
    def T(self) -> Fraction:
        return frac(self.period)

    @property
    def C(self) -> Fraction:
        return frac(self.wcet)

    @property
    def D(self) -> Fraction:
        return frac(self.deadline)

    @property
    def B(self) -> Fraction:
        return frac(self.blocking)

    @property
    def utilisation(self) -> float:
        return float(self.C / self.T)


def order_tasks(tasks: Sequence[Task], order: str = "rm") -> list[Task]:
    """Tasks from the highest to the lowest priority.

    ``rm`` rate monotonic (shorter period first), ``dm`` deadline monotonic,
    ``given`` uses each task's ``priority`` (larger first). Ties keep input order.
    """
    tasks = list(tasks)
    if order == "given":
        if any(t.priority is None for t in tasks):
            raise SchedError("order 'given' needs a priority on every task")
        return sorted(tasks, key=lambda t: -t.priority)
    if order == "rm":
        return sorted(tasks, key=lambda t: t.T)
    if order == "dm":
        return sorted(tasks, key=lambda t: t.D)
    raise SchedError(f"unknown priority order {order!r} (rm, dm, given)")


def with_priorities(tasks: Sequence[Task]) -> list[Task]:
    """Copy of an ordered list with explicit priorities n, n-1, ..., 1."""
    n = len(tasks)
    return [replace(t, priority=n - i) for i, t in enumerate(tasks)]


# ------------------------------------------------------------------ utilisation tests
def utilisation(tasks: Iterable[Task]) -> float:
    return float(sum((t.C / t.T for t in tasks), Fraction(0)))


def ll_bound(n: int) -> float:
    """Liu-Layland bound n(2^(1/n) - 1); tends to ln 2 = 0.6931."""
    n = int(n)
    if n < 1:
        raise SchedError("n must be >= 1")
    return n * (2 ** (1.0 / n) - 1)


def hyperbolic_product(tasks: Iterable[Task]) -> float:
    return math.prod(t.utilisation + 1.0 for t in tasks)


def is_harmonic(tasks: Sequence[Task]) -> bool:
    """True when every period divides every longer period (bound becomes U <= 1)."""
    ps = sorted(t.T for t in tasks)
    return all((b / a).denominator == 1 for i, a in enumerate(ps) for b in ps[i + 1:])


def hyperperiod(tasks: Iterable[Task]) -> float:
    return float(_hyper([t.T for t in tasks]))


def _hyper(periods: Sequence[Fraction]) -> Fraction:
    num = reduce(lambda a, b: a * b // math.gcd(a, b), [p.numerator for p in periods])
    den = reduce(math.gcd, [p.denominator for p in periods])
    return Fraction(num, den)


@dataclass
class UtilisationTests:
    n: int
    u: float
    ll_bound: float
    ll_pass: bool
    hyperbolic: float
    hyperbolic_pass: bool
    harmonic: bool
    harmonic_pass: bool
    necessary_pass: bool          # U <= 1

    def as_dict(self) -> dict:
        return dict(self.__dict__)


def utilisation_tests(tasks: Sequence[Task]) -> UtilisationTests:
    u = utilisation(tasks)
    n = len(tasks)
    b = ll_bound(n)
    h = hyperbolic_product(tasks)
    harm = is_harmonic(tasks)
    implicit = all(t.D == t.T for t in tasks)
    return UtilisationTests(n=n, u=u, ll_bound=b, ll_pass=implicit and u <= b + 1e-15,
                            hyperbolic=h, hyperbolic_pass=implicit and h <= 2.0 + 1e-15,
                            harmonic=harm, harmonic_pass=implicit and harm and u <= 1.0 + 1e-15,
                            necessary_pass=u <= 1.0 + 1e-15)


# ------------------------------------------------------------------ response-time analysis
@dataclass
class Response:
    name: str
    priority_rank: int            # 0 = highest
    wcet: float
    period: float
    deadline: float
    blocking: float
    response: float | None        # None when the iteration passes the deadline
    iterations: list[float] = field(default_factory=list)
    schedulable: bool = True

    @property
    def slack(self) -> float | None:
        return None if self.response is None else self.deadline - self.response

    def as_dict(self) -> dict:
        d = dict(self.__dict__)
        d["slack"] = self.slack
        return d


def _rta_one(C: Fraction, B: Fraction, D: Fraction, hp: Sequence[tuple[Fraction, Fraction]],
             max_iter: int = 100000) -> tuple[Fraction | None, list[Fraction]]:
    R = C + B
    its = [R]
    for _ in range(max_iter):
        Rn = C + B + sum((math.ceil(R / Tj) * Cj for Tj, Cj in hp), Fraction(0))
        if Rn > D:
            its.append(Rn)
            return None, its
        if Rn == R:
            return R, its
        its.append(Rn)
        R = Rn
    raise SchedError("response-time iteration did not converge")  # pragma: no cover


def rta(tasks: Sequence[Task], order: str = "rm", blocking: Sequence[float] | None = None) -> list[Response]:
    """Exact worst-case response times under pre-emptive fixed priorities.

    ``tasks`` are put in priority order by ``order`` (``given`` keeps priorities).
    ``blocking`` overrides each task's B (same order as the *input* list).
    Returns one :class:`Response` per task in priority order.
    """
    if blocking is not None:
        tasks = [replace(t, blocking=b) for t, b in zip(tasks, blocking)]
    ts = order_tasks(tasks, order)
    out = []
    for i, t in enumerate(ts):
        if t.D > t.T:
            raise SchedError(f"{t.name}: deadline beyond the period needs busy-period analysis (not built)")
        hp = [(u.T, u.C) for u in ts[:i]]
        R, its = _rta_one(t.C, t.B, t.D, hp)
        out.append(Response(t.name, i, float(t.C), float(t.T), float(t.D), float(t.B),
                            None if R is None else float(R), [float(x) for x in its], R is not None))
    return out


def schedulable(tasks: Sequence[Task], order: str = "rm") -> bool:
    return all(r.schedulable for r in rta(tasks, order))


# ------------------------------------------------------------------ scheduling points (exact)
def _points(ts: Sequence[Task], i: int) -> list[Fraction]:
    D = ts[i].D
    pts = {D}
    for t in ts[: i + 1]:
        k = 1
        while k * t.T <= D:
            pts.add(k * t.T)
            k += 1
    return sorted(pts)


def breakdown_factor(tasks: Sequence[Task], order: str = "rm") -> float:
    """Largest k such that the set stays schedulable with every WCET multiplied by k
    (blocking terms unscaled). Exact: k = min_i max_{t in S_i} (t - B_i) / W_i(t),
    with W_i(t) = sum_{j <= i} C_j ceil(t / T_j) over the scheduling points S_i."""
    ts = order_tasks(tasks, order)
    ks = []
    for i, ti in enumerate(ts):
        best = Fraction(0)
        for t in _points(ts, i):
            W = sum((u.C * (math.ceil(t / u.T) if j < i else 1) for j, u in enumerate(ts[: i + 1])), Fraction(0))
            if W > 0:
                best = max(best, (t - ti.B) / W)
        ks.append(best)
    return float(min(ks))


def max_wcet(tasks: Sequence[Task], name: str, keep: Sequence[str] | None = None,
             order: str = "rm") -> float:
    """Largest WCET of task ``name`` that keeps the tasks named in ``keep`` (default:
    all) schedulable, the other WCETs fixed. Exact, from the scheduling points."""
    ts = order_tasks(tasks, order)
    names = [t.name for t in ts]
    if name not in names:
        raise SchedError(f"no task {name!r}")
    x = names.index(name)
    keep = list(keep) if keep else names
    limit = None
    for kname in keep:
        i = names.index(kname)
        if i < x:
            continue                       # a higher-priority task does not see task x
        best = None
        for t in _points(ts, i):
            others = ts[i].B + sum((u.C * (math.ceil(t / u.T) if j < i else 1)
                                    for j, u in enumerate(ts[: i + 1]) if j != x), Fraction(0))
            n_x = 1 if i == x else math.ceil(t / ts[x].T)
            c = (t - others) / n_x
            best = c if best is None else max(best, c)
        limit = best if limit is None else min(limit, best)
    if limit is None:
        raise SchedError(f"none of {keep} has a priority at or below {name}")
    return float(limit)


def scaled(tasks: Sequence[Task], k: float) -> list[Task]:
    """Copy with every WCET multiplied by k."""
    return [replace(t, wcet=float(frac(t.wcet) * frac(k))) for t in tasks]


# ------------------------------------------------------------------ blocking terms
@dataclass
class CriticalSection:
    task: str
    resource: str
    length: float


def ceilings(tasks: Sequence[Task], sections: Sequence[CriticalSection]) -> dict[str, int]:
    prio = {t.name: t.priority for t in tasks}
    out: dict[str, int] = {}
    for cs in sections:
        out[cs.resource] = max(out.get(cs.resource, -10 ** 9), prio[cs.task])
    return out


def blocking_terms(tasks: Sequence[Task], sections: Sequence[CriticalSection],
                   protocol: str = "pcp", order: str = "rm") -> dict[str, float]:
    """Worst-case blocking B_i per task.

    ``pcp`` (priority ceiling or immediate ceiling): the longest single critical
    section of a lower-priority task on a resource whose ceiling is at least the
    task's priority. ``pip`` (priority inheritance): the smaller of the sum over
    lower-priority tasks and the sum over resources of the longest such section
    (Sha, Rajkumar and Lehoczky 1990). ``none``: 0 (inversion is unbounded).
    """
    ts = with_priorities(order_tasks(tasks, order)) if order != "given" else order_tasks(tasks, order)
    prio = {t.name: t.priority for t in ts}
    for cs in sections:
        if cs.task not in prio:
            raise SchedError(f"critical section names unknown task {cs.task!r}")
    ceil = ceilings(ts, sections)
    out = {}
    for t in ts:
        cand = [cs for cs in sections if prio[cs.task] < t.priority and ceil[cs.resource] >= t.priority]
        if protocol in ("pcp", "ipcp"):
            b = max((frac(cs.length) for cs in cand), default=Fraction(0))
        elif protocol == "pip":
            by_task: dict[str, Fraction] = {}
            by_res: dict[str, Fraction] = {}
            for cs in cand:
                by_task[cs.task] = max(by_task.get(cs.task, Fraction(0)), frac(cs.length))
                by_res[cs.resource] = max(by_res.get(cs.resource, Fraction(0)), frac(cs.length))
            b = min(sum(by_task.values(), Fraction(0)), sum(by_res.values(), Fraction(0)))
        elif protocol == "none":
            b = Fraction(0)
        else:
            raise SchedError(f"unknown protocol {protocol!r} (pcp, ipcp, pip, none)")
        out[t.name] = float(b)
    return out


# ------------------------------------------------------------------ simulation (second route)
@dataclass
class SimResult:
    horizon: float
    worst_response: dict[str, float]
    misses: dict[str, int]
    jobs: dict[str, int]
    busy_time: float
    segments: list[tuple[float, float, str]]

    @property
    def busy_fraction(self) -> float:
        return self.busy_time / self.horizon if self.horizon else 0.0


def simulate(tasks: Sequence[Task], order: str = "rm", horizon: float | None = None,
             keep_segments: bool = True) -> SimResult:
    """Exact event-driven pre-emptive fixed-priority schedule.

    Releases at ``offset + k T``; WCET demand per job; blocking is not simulated
    (use :mod:`c2o_fsw_kit.inversion` for shared resources). A job that passes its
    deadline is counted as a miss and continues. Default horizon: one hyperperiod
    plus the largest offset. Jobs still running at the horizon are finished (their
    response counts) so a lowest-priority job released near the end is not lost.
    """
    ts = order_tasks(tasks, order)
    H = (frac(horizon) if horizon is not None
         else _hyper([t.T for t in ts]) + max((frac(t.offset) for t in ts), default=Fraction(0)))
    n = len(ts)
    nxt = [frac(t.offset) for t in ts]          # next release time per task
    queue: list[list] = [[] for _ in range(n)]  # per task: [release, remaining]
    worst = {t.name: Fraction(0) for t in ts}
    miss = {t.name: 0 for t in ts}
    jobs = {t.name: 0 for t in ts}
    busy = Fraction(0)
    segs: list[tuple[Fraction, Fraction, str]] = []
    now = Fraction(0)
    while True:
        # release every job due now (only before the horizon)
        for i, t in enumerate(ts):
            while nxt[i] <= now and nxt[i] < H:
                queue[i].append([nxt[i], t.C])
                jobs[t.name] += 1
                nxt[i] += t.T
        run = next((i for i in range(n) if queue[i]), None)
        future = [x for x in nxt if x < H]
        if run is None:
            if not future:
                break
            now = min(future)
            continue
        job = queue[run][0]
        t_next = min(future) if future else None
        finish = now + job[1]
        end = finish if t_next is None or finish <= t_next else t_next
        if end > now:
            busy += min(end, H) - now if now < H else 0
            if keep_segments:
                if segs and segs[-1][2] == ts[run].name and segs[-1][1] == now:
                    segs[-1] = (segs[-1][0], end, ts[run].name)
                else:
                    segs.append((now, end, ts[run].name))
        job[1] -= end - now
        now = end
        if job[1] == 0:
            r = now - job[0]
            worst[ts[run].name] = max(worst[ts[run].name], r)
            if r > ts[run].D:
                miss[ts[run].name] += 1
            queue[run].pop(0)
    return SimResult(float(H), {k: float(v) for k, v in worst.items()}, miss, jobs, float(busy),
                     [(float(a), float(b), s) for a, b, s in segs])


# ------------------------------------------------------------------ watchdog helper
def watchdog_kick_interval(period: float, response: float, bcet: float) -> float:
    """Longest interval between two kicks issued at the end of successive jobs of a
    task: release k at 0 finishing as early as ``bcet``, release k+1 finishing as
    late as ``period + response``."""
    return float(frac(period) + frac(response) - frac(bcet))


def missed_kicks_tolerated(timeout: float, kick_interval: float) -> int:
    return int(frac(timeout) // frac(kick_interval)) - 1
