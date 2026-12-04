"""Scalar wrappers that ``benchmarks/*.yaml`` call through ``c2o_core.bench``.

Task sets in a benchmark file are lists ``[[name, T, C], ...]`` or
``[[name, T, C, D, B]]`` in the benchmark's own time unit (the published one);
each wrapper returns the number the source prints, in that unit. The wrappers
call the same functions as the case files; they add no method of their own.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from . import dictionary as dct
from . import inversion as inv
from . import pus as pusmod
from . import sched

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"


def _tasks(tasks) -> list[sched.Task]:
    out = []
    for t in tasks:
        name, T, C = t[0], t[1], t[2]
        D = t[3] if len(t) > 3 and t[3] is not None else None
        B = t[4] if len(t) > 4 else 0.0
        P = t[5] if len(t) > 5 else None
        out.append(sched.Task(str(name), T, C, D, P, B))
    return out


def ll_bound(n: int) -> float:
    return sched.ll_bound(int(n))


def utilisation(tasks) -> float:
    return sched.utilisation(_tasks(tasks))


def response(tasks, task: str, order: str = "rm") -> float:
    r = next(x for x in sched.rta(_tasks(tasks), order) if x.name == task)
    if r.response is None:
        raise ValueError(f"{task} misses its deadline")
    return r.response


def simulated_response(tasks, task: str, order: str = "rm") -> float:
    return sched.simulate(_tasks(tasks), order).worst_response[task]


def breakdown(tasks) -> float:
    return sched.breakdown_factor(_tasks(tasks))


def max_wcet(tasks, task: str, keep: list) -> float:
    return sched.max_wcet(_tasks(tasks), task, keep)


def pcp_blocking(tasks, sections, task: str) -> float:
    """``sections``: [[task, resource, length], ...]; priorities by deadline (``dm``)."""
    cs = [sched.CriticalSection(str(a), str(b), c) for a, b, c in sections]
    return sched.blocking_terms(_tasks(tasks), cs, "pcp", "dm")[task]


def inversion_response(jobs, job: str, protocol: str) -> float:
    """``jobs``: [[name, priority, release, [[cpu, d] | [cs, mutex, d], ...]], ...] (ms)."""
    js = [inv.Job(str(n), int(p), r, [tuple(s) for s in segs]) for n, p, r, segs in jobs]
    return inv.simulate_jobs(js, protocol).response[job]


def fprime_count(path: str, section: str) -> float:
    d = dct.load_fprime(BENCH_DIR / path)
    return float(len({"commands": d.commands, "telemetry": d.telemetry, "events": d.events,
                      "parameters": d.parameters}[section]))


def fprime_value(path: str, section: str, name: str, field: str) -> float:
    d = dct.load_fprime(BENCH_DIR / path)
    obj = getattr(d, section)[name]
    return float(getattr(obj, field))


@lru_cache(maxsize=1)
def _eosat1() -> dct.Dictionary:
    return dct.load_eosat1()


@lru_cache(maxsize=1)
def _we63() -> dct.DictDiff:
    return dct.diff(_eosat1(), dct.load("xtce"), sections=("commands", "telemetry"))


@lru_cache(maxsize=1)
def _coverage() -> pusmod.Coverage:
    return pusmod.coverage()


def eosat1_xtce(section: str, field: str) -> float:
    """WE6.3 numbers: matched / only_a / only_b / mismatches per section, or hk_without_container."""
    d = _we63()
    if section == "hk":
        return float(len(d.hk[field]))
    s = d.sections[section]
    return float(len(s.matched) if field == "matched" else len(getattr(s, field)))


def eosat1_count(what: str) -> float:
    return float(_eosat1().counts()[what])


def pus_total(key: str) -> float:
    v = _coverage().totals[key]
    return float(len(v) if isinstance(v, (list, dict)) else v)


def pus_standard_count(kind: str, service: int) -> float:
    return float(len(pusmod.load_standard().of(kind, int(service))))


def hyperbolic(tasks) -> float:
    return sched.hyperbolic_product(_tasks(tasks))
