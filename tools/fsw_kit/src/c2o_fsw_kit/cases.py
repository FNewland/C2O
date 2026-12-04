"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.fsw_kit.sched/1``       task set: utilisation tests, response-time analysis,
  blocking, simulation over the hyperperiod, breakdown, WCET sensitivity, scaling,
  watchdog kick interval
* ``c2o.fsw_kit.inversion/1``   jobs sharing mutexes under none / pip / ipcp
* ``c2o.fsw_kit.dictdiff/1``    two TM/TC dictionaries (eosat1, xtce, fprime) compared
* ``c2o.fsw_kit.pus_coverage/1`` PUS-C service and subservice coverage of EOSAT-1
* ``c2o.fsw_kit.dictmap/1``     name map for ``dictdiff`` (separate file)

Times are strings with units (``"70 ms"``, ``"0.5 s"``) or ``{eosat1: ...}``
references (config keys with a unit suffix, or ``ext:<key>`` from an
``extensions:`` overlay such as ``examples/eosat1/s7_extensions.yaml``). A bare
number for a time is refused because the unit would be a guess. A task may
give ``rate`` (a frequency) instead of ``period``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from ._core import casefile, eosat1, numbers, units
from . import dictionary as dct
from . import inversion as inv
from . import pus as pusmod
from . import sched


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str                      # English text (also the JSON/YAML output)
    passed: bool
    detail: str
    key: str | None = None         # i18n key for the Markdown report
    kw: dict = field(default_factory=dict)

    def text(self, lang: str | None = None) -> str:
        if self.key is None:
            return self.name
        from ._core import i18n
        return i18n.t(self.key, lang, **self.kw)


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)     # "engineering estimate" notes

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "labels": self.labels,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ loading helpers
def _read(path: Path) -> dict:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _load(path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path]:
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _has_ref(raw):
        ext = [(path.parent / e).resolve() for e in raw.get("extensions", []) or []]
        cfg = (eosat1.load(eosat1_root, numbers=None, extensions=ext) if eosat1_root
               else eosat1.load(numbers=None, extensions=ext))
    doc = casefile.load_case(path, schema, allowed | {"title", "note", "extensions"}, eosat1=cfg)
    doc["_raw"] = raw
    return doc, path.parent


def _time(value, raw, key: str) -> float:
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        raise CaseError(f"{key}: give a unit (for example \"{raw} ms\")")
    return units.parse(raw, "time")


def _freq(value, raw, key: str) -> float:
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        raise CaseError(f"{key}: give a unit (for example \"{raw} Hz\")")
    return units.parse(raw, "frequency")


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


def _ms(x: float | None) -> float | None:
    return None if x is None else round(x * 1e3, 9)


# ------------------------------------------------------------------ sched
TASK_KEYS = {"name", "period", "rate", "wcet", "deadline", "priority", "blocking", "offset", "note"}
SCHED_KEYS = {"tasks", "order", "critical_sections", "protocol", "simulate", "breakdown", "max_wcet",
              "scale", "watchdog", "expect", "checks"}


def tasks_from_case(case: dict) -> list[sched.Task]:
    raw = case["_raw"]
    out = []
    for i, (t, r) in enumerate(zip(case.get("tasks") or [], raw.get("tasks") or [])):
        unknown = set(t) - TASK_KEYS
        if unknown:
            raise CaseError(f"tasks[{i}]: unknown keys {sorted(unknown)}")
        key = f"tasks[{i}]"
        if ("period" in t) == ("rate" in t):
            raise CaseError(f"{key}: give exactly one of period or rate")
        period = (_time(t["period"], r["period"], key + ".period") if "period" in t
                  else 1.0 / _freq(t["rate"], r["rate"], key + ".rate"))
        out.append(sched.Task(
            name=str(t["name"]), period=period, wcet=_time(t["wcet"], r["wcet"], key + ".wcet"),
            deadline=_time(t["deadline"], r["deadline"], key + ".deadline") if "deadline" in t else None,
            priority=t.get("priority"),
            blocking=_time(t["blocking"], r["blocking"], key + ".blocking") if "blocking" in t else 0.0,
            offset=_time(t["offset"], r["offset"], key + ".offset") if "offset" in t else 0.0))
    if not out:
        raise CaseError("tasks: at least one task")
    return out


def run_sched(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.fsw_kit.sched/1", SCHED_KEYS, eosat1_root)
    raw = case["_raw"]
    order = case.get("order", "rm")
    tasks = tasks_from_case(case)
    res = CaseResult("sched", case.get("title", "schedulability"), {})
    inputs = [(t.name, t.period, t.wcet, t.deadline, t.priority, t.blocking) for t in tasks]
    # blocking from critical sections
    if case.get("critical_sections"):
        cs = [sched.CriticalSection(str(c["task"]), str(c["resource"]),
                                    _time(c["length"], rc["length"], f"critical_sections[{i}].length"))
              for i, (c, rc) in enumerate(zip(case["critical_sections"], raw["critical_sections"]))]
        proto = case.get("protocol", "pcp")
        b = sched.blocking_terms(tasks, cs, proto, order)
        tasks = [sched.Task(t.name, t.period, t.wcet, t.deadline, t.priority, b[t.name], t.offset) for t in tasks]
        res.data["blocking"] = {"protocol": proto, "B_ms": {k: _ms(v) for k, v in b.items()}}
        res.labels.append("blocking terms: engineering estimate (closed-form bound, checked by simulation)")
    ut = sched.utilisation_tests(tasks)
    res.data["utilisation"] = ut.as_dict()
    _row(res.rows, "Total utilisation U", ut.u, "-", inputs, f"sum C/T; Liu-Layland bound n={ut.n}: {ut.ll_bound:.4f}")
    resp = sched.rta(tasks, order)
    res.data["rta"] = [dict(r.as_dict(), response_ms=_ms(r.response), iterations_ms=[_ms(x) for x in r.iterations])
                       for r in resp]
    sim = None
    if case.get("simulate", True):
        sim = sched.simulate([sched.Task(t.name, t.period, t.wcet, t.deadline, t.priority, 0.0, t.offset)
                              for t in tasks], order, keep_segments=False)
        res.data["simulation"] = {"horizon_s": sim.horizon, "worst_response_ms": {k: _ms(v) for k, v in
                                                                                 sim.worst_response.items()},
                                  "misses": sim.misses, "busy_fraction": sim.busy_fraction}
    table = []
    for r in resp:
        sim_r = sim.worst_response.get(r.name) if sim else None
        chk = f"simulation over the hyperperiod {_ms(sim_r):g} ms" if sim_r is not None else "-"
        if r.blocking:
            chk = f"blocking B = {_ms(r.blocking):g} ms (C + B = {_ms(r.wcet + r.blocking):g} ms for the highest task)"
        table.append([r.name, _ms(r.period), _ms(r.wcet), _ms(r.deadline), _ms(r.blocking),
                      "-" if r.response is None else _ms(r.response),
                      "-" if sim_r is None else _ms(sim_r), "yes" if r.schedulable else "NO"])
        if r.response is not None:
            _row(res.rows, f"Response time {r.name}", _ms(r.response), "ms", inputs, chk)
    res.tables.append(("rta", ["task", "T (ms)", "C (ms)", "D (ms)", "B (ms)", "R (ms)", "R sim (ms)",
                               "schedulable"], table))
    chk = case.get("checks", {}) or {}
    if chk.get("schedulable", True):
        res.checks.append(Check("every task meets its deadline (RTA)", all(r.schedulable for r in resp), key="fsw.check.deadlines", detail=
                                ", ".join(f"{r.name} {_ms(r.response) if r.response is not None else 'miss'}"
                                          for r in resp)))
    if sim is not None and not any(t.blocking for t in tasks):
        agree = all(r.response is not None and abs(r.response - sim.worst_response[r.name]) < 1e-12
                    for r in resp) if all(r.schedulable for r in resp) else True
        res.checks.append(Check("RTA equals the simulated worst case (second route)", agree, key="fsw.check.rta_sim", detail=
                                f"{[_ms(r.response) for r in resp]} vs {[_ms(sim.worst_response[r.name]) for r in resp]}"))
    if case.get("breakdown", False):
        k = sched.breakdown_factor(tasks, order)
        res.data["breakdown"] = {"factor": k, "utilisation": k * ut.u}
        _row(res.rows, "Breakdown factor (all WCETs x k)", k, "-", inputs,
             f"U at breakdown {k * ut.u:.4f}; scheduling points (Lehoczky 1989)")
    for i, m in enumerate(case.get("max_wcet", []) or []):
        c = sched.max_wcet(tasks, m["task"], m.get("keep"), order)
        res.data.setdefault("max_wcet", []).append({"task": m["task"], "keep": m.get("keep"), "max_wcet_ms": _ms(c)})
        _row(res.rows, f"Largest WCET of {m['task']} keeping {', '.join(m.get('keep') or ['all'])} schedulable",
             _ms(c), "ms", [inputs, m], "exact over the scheduling points")
    for i, s in enumerate(case.get("scale", []) or []):
        if "factor" in s:
            k = float(s["factor"])
        elif "target_utilisation" in s:
            k = float(s["target_utilisation"]) / ut.u
        else:
            raise CaseError(f"scale[{i}]: give factor or target_utilisation")
        sr = sched.rta(sched.scaled(tasks, k), order)
        res.data.setdefault("scale", []).append({"factor": k, "response_ms": {r.name: _ms(r.response) for r in sr},
                                                 "schedulable": all(r.schedulable for r in sr)})
    wd = case.get("watchdog")
    if wd:
        rw = raw["watchdog"]
        name = wd["task"]
        r = next(x for x in resp if x.name == name)
        bcet = _time(wd["bcet"], rw["bcet"], "watchdog.bcet")
        if "timeout" in wd:
            timeout = _time(wd["timeout"], rw["timeout"], "watchdog.timeout")
        else:
            timeout = float(wd["timeout_ticks"]) / _freq(wd["tick_rate"], rw["tick_rate"], "watchdog.tick_rate")
        kick = sched.watchdog_kick_interval(r.period, r.response, bcet)
        n = sched.missed_kicks_tolerated(timeout, kick)
        res.data["watchdog"] = {"task": name, "timeout_s": timeout, "kick_interval_max_ms": _ms(kick),
                                "kick_interval_if_bcet_eq_wcet_ms": _ms(sched.watchdog_kick_interval(
                                    r.period, r.response, r.wcet)),
                                "missed_kicks_tolerated": n, "detection_latency_worst_s": timeout + kick}
        _row(res.rows, f"Worst kick interval ({name})", _ms(kick), "ms", [inputs, bcet],
             f"T + R - BCET; bounded by T + R = {_ms(r.period + r.response):g} ms")
    exp = case.get("expect") or {}
    if exp:
        rexp = raw.get("expect") or {}
        tol = _time(exp["tolerance"], rexp["tolerance"], "expect.tolerance") if "tolerance" in exp else 1e-9
        for name, v in (exp.get("response") or {}).items():
            want = _time(v, (rexp.get("response") or {})[name], f"expect.response.{name}")
            got = next(r.response for r in resp if r.name == name)
            res.checks.append(Check(f"response of {name} reproduces {v}", got is not None and abs(got - want) <= tol,
                                    key="fsw.check.response", kw={"name": name, "value": v}, detail=
                                    f"{_ms(got)} ms"))
        if "utilisation" in exp:
            res.checks.append(Check(f"U reproduces {exp['utilisation']}", abs(ut.u - float(exp["utilisation"])) <= 5e-5,
                                    key="fsw.check.utilisation", kw={"value": exp["utilisation"]}, detail=
                                    f"{ut.u:.6f}"))
    return res


# ------------------------------------------------------------------ inversion
INV_KEYS = {"jobs", "protocols", "expect"}


def jobs_from_case(case: dict) -> list[inv.Job]:
    raw = case["_raw"]
    out = []
    for i, (j, r) in enumerate(zip(case.get("jobs") or [], raw.get("jobs") or [])):
        unknown = set(j) - {"name", "priority", "release", "deadline", "segments", "note"}
        if unknown:
            raise CaseError(f"jobs[{i}]: unknown keys {sorted(unknown)}")
        segs = []
        for k, (s, rs) in enumerate(zip(j["segments"], r["segments"])):
            key = f"jobs[{i}].segments[{k}]"
            if not isinstance(s, list) or s[0] not in ("cpu", "cs"):
                raise CaseError(f"{key}: [cpu, \"1 ms\"] or [cs, mutex, \"2 ms\"]")
            d = _time(s[-1], rs[-1], key)
            segs.append(("cpu", d) if s[0] == "cpu" else ("cs", str(s[1]), d))
        out.append(inv.Job(str(j["name"]), int(j["priority"]), _time(j["release"], r["release"], f"jobs[{i}].release"),
                           segs, _time(j["deadline"], r["deadline"], f"jobs[{i}].deadline") if "deadline" in j else None))
    return out


def run_inversion(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.fsw_kit.inversion/1", INV_KEYS, eosat1_root)
    jobs = jobs_from_case(case)
    protos = case.get("protocols", list(inv.PROTOCOLS))
    res = CaseResult("inversion", case.get("title", "priority inversion"), {})
    inputs = [(j.name, j.priority, j.release, j.segments, j.deadline) for j in jobs]
    out = inv.compare(jobs, protos)
    res.data["protocols"] = {p: r.as_dict() for p, r in out.items()}
    table = []
    for j in jobs:
        table.append([j.name, j.priority, _ms(j.release), _ms(j.demand())] +
                     [_ms(out[p].response[j.name]) for p in protos] + [_ms(j.deadline) if j.deadline else "-"])
    res.tables.append(("inversion", ["job", "priority", "release (ms)", "demand (ms)"] +
                       [f"R {p} (ms)" for p in protos] + ["D (ms)"], table))
    for p, r in out.items():
        for j in jobs:
            _row(res.rows, f"Response {j.name} ({p})", _ms(r.response[j.name]), "ms", inputs,
                 "exact event-driven simulation")
    exp = case.get("expect") or {}
    rexp = case["_raw"].get("expect") or {}
    for p, by in exp.items():
        for name, v in by.items():
            want = _time(v, rexp[p][name], f"expect.{p}.{name}")
            got = out[p].response[name]
            res.checks.append(Check(f"{p}: response of {name} reproduces {v}", abs(got - want) <= 1e-9,
                                    key="fsw.check.inv_response", kw={"p": p, "name": name, "value": v}, detail=
                                    f"{_ms(got)} ms"))
    for p, r in out.items():
        for j in jobs:
            if r.deadline_met[j.name] is False and p != "none":
                res.checks.append(Check(f"{p}: {j.name} meets its deadline", False, key="fsw.check.inv_deadline",
                                            kw={"p": p, "name": j.name}, detail=f"{_ms(r.response[j.name])} ms"))
    return res


# ------------------------------------------------------------------ dictionary diff
DD_KEYS = {"a", "b", "mapping", "rule", "sections", "scope", "compare_ids", "compare_types",
           "compare_arg_names", "expect", "export_fprime"}
MAP_SCHEMA = "c2o.fsw_kit.dictmap/1"


def load_mapping(path: Path) -> dict:
    doc = _read(path)
    if doc.get("schema") != MAP_SCHEMA:
        raise CaseError(f"{path}: schema must be {MAP_SCHEMA}")
    unknown = set(doc) - {"schema", "title", "note", "commands", "telemetry", "events"}
    if unknown:
        raise CaseError(f"{path}: unknown keys {sorted(unknown)}")
    return {k: dict(doc.get(k) or {}) for k in ("commands", "telemetry", "events")}


def _side(spec: dict, base: Path, eosat1_root, key: str) -> dct.Dictionary:
    if not isinstance(spec, dict) or "kind" not in spec:
        raise CaseError(f"{key}: give {{kind: eosat1|xtce|fprime, path: ...}}")
    unknown = set(spec) - {"kind", "path"}
    if unknown:
        raise CaseError(f"{key}: unknown keys {sorted(unknown)}")
    kind = spec["kind"]
    p = spec.get("path")
    if kind == "eosat1":
        return dct.load_eosat1(p and (base / p).resolve() or eosat1_root)
    if kind == "xtce" and p is None:
        root = Path(eosat1_root) if eosat1_root else eosat1.default_root()
        return dct.load_xtce(root / "xtce" / "eosat1.xml")
    if p is None:
        raise CaseError(f"{key}: path needed for kind {kind}")
    return dct.load(kind, (base / p).resolve())


def run_dictdiff(path, eosat1_root=None) -> CaseResult:
    case, base = _load(path, "c2o.fsw_kit.dictdiff/1", DD_KEYS, eosat1_root)
    a = _side(case["a"], base, eosat1_root, "a")
    b = _side(case["b"], base, eosat1_root, "b")
    mapping = load_mapping((base / case["mapping"]).resolve()) if case.get("mapping") else None
    secs = case.get("sections", ["commands", "telemetry", "events"])
    d = dct.diff(a, b, mapping, case.get("rule"), secs, case.get("scope"),
                 bool(case.get("compare_ids", False)), bool(case.get("compare_types", True)),
                 bool(case.get("compare_arg_names", True)))
    res = CaseResult("dictdiff", case.get("title", f"dictionary diff {a.name} / {b.name}"), d.as_dict())
    res.data["counts"] = {"a": a.counts(), "b": b.counts()}
    table = []
    for k, s in d.sections.items():
        table.append([k, s.n_a, s.n_b, len(s.matched), len(s.only_a), len(s.only_b), len(s.mismatches)])
        _row(res.rows, f"{k}: matched {a.name} / {b.name}", len(s.matched), "-", [a.source, b.source, k],
             f"only in A {len(s.only_a)}, only in B {len(s.only_b)}, mismatches {len(s.mismatches)}")
    res.tables.append(("dictdiff", ["section", "A", "B", "matched", "only A", "only B", "mismatches"], table))
    if d.hk is not None:
        res.tables.append(("hk", ["HK SIDs (A)", "containers (B)", "SIDs without container"],
                           [[", ".join(map(str, d.hk["sids"])), ", ".join(map(str, d.hk["containers"])),
                             ", ".join(map(str, d.hk["without_container"])) or "-"]]))
    exp = case.get("expect")
    if exp is None:
        res.checks.append(Check("dictionaries agree", d.clean, key="fsw.check.dict_agree",
                                detail="see sections" if not d.clean else "no difference"))
    else:
        for sec, want in exp.items():
            if sec == "hk_without_container":
                got = d.hk["without_container"] if d.hk else []
                res.checks.append(Check("HK SIDs without a container", got == list(want), key="fsw.check.hk_containers", detail=f"{got}"))
                continue
            s = d.sections[sec]
            for field_, v in want.items():
                got = len(s.matched) if field_ == "matched" else (
                    len(getattr(s, field_)) if field_ in ("only_a", "only_b", "mismatches") else getattr(s, field_))
                res.checks.append(Check(f"{sec}.{field_} = {v}", got == v, key="fsw.check.equals", kw={"what": f"{sec}.{field_}", "value": v},
                                         detail=f"{got}"))
    if case.get("export_fprime"):
        out = (base / case["export_fprime"]).resolve()
        dct.write_fprime(a, out)
        res.data["exported"] = str(out)
    return res


# ------------------------------------------------------------------ PUS coverage
PUS_KEYS = {"standard", "tm_declared", "expect"}


def run_pus(path, eosat1_root=None) -> CaseResult:
    case, _ = _load(path, "c2o.fsw_kit.pus_coverage/1", PUS_KEYS, eosat1_root)
    tm = [tuple(int(x) for x in t) for t in case.get("tm_declared", []) or []]
    cov = pusmod.coverage(eosat1_root, case.get("standard", "ecss-e-st-70-41c"), tm)
    res = CaseResult("pus", case.get("title", "PUS-C coverage"), cov.as_dict())
    table = []
    for r in cov.services:
        caps = "; ".join(f"{k} {v}" for k, v in r.capacities.items() if k != "stores")
        if "stores" in r.capacities:
            caps = (caps + "; " if caps else "") + ", ".join(
                f"store {s['id']} {s['name']}: {s['capacity_packets']}" for s in r.capacities["stores"])
        table.append([r.service, r.label, r.n_tc,
                      ", ".join(f"{s}{'*' if c == 'mission' else ('!' if c == 'nonstandard' else '')}"
                                for s, c in r.tc_classes.items()) or "-",
                      ", ".join(f"{s}{'*' if c == 'mission' else ('!' if c == 'nonstandard' else '')}"
                                for s, c in r.tm_classes.items()) or "-",
                      f"{r.std_tc_used}/{r.std_tc}", caps or "-"])
    res.tables.append(("services", ["service", "label", "TCs", "TC subtypes", "TM subtypes (lower bound)",
                                    "standard TC types used", "capacity"], table))
    sub = [[s.service, s.subservice, f"{len(s.used_tc)}/{len(s.std_tc)}", f"{len(s.used_tm)}/{len(s.std_tm)}",
            ", ".join(map(str, s.used_tc)) or "-"] for s in cov.subservices
           if any(r.service == s.service and (r.n_tc or r.tm_subtypes) for r in cov.services)]
    res.tables.append(("subservices", ["service", "subservice", "TC types used/defined", "TM types used/defined",
                                       "TC subtypes used"], sub))
    t = cov.totals
    inputs = cov.provenance
    _row(res.rows, "Telecommands in the catalogue", t["telecommands"], "-", inputs,
         f"sum over services = {sum(t['tc_per_service'].values())}")
    _row(res.rows, "Telecommand services / configured services", f"{t['tc_services']} / {t['configured_services']}",
         "-", inputs, f"configured without TC: {t['configured_without_tc']}")
    _row(res.rows, "S8 functions", t["s8_functions"], "-", inputs, "func_id unique")
    _row(res.rows, "TCs per service", ", ".join(f"S{k} {v}" for k, v in t["tc_per_service"].items()), "-", inputs,
         f"sum = {sum(t['tc_per_service'].values())}")
    exp = case.get("expect") or {}
    for k, v in exp.items():
        if k == "tc_per_service":
            got = {int(a): b for a, b in t["tc_per_service"].items()}
            res.checks.append(Check("TCs per service", got == {int(a): b for a, b in v.items()}, key="fsw.check.tc_per_service",
                                    detail=f"{got}"))
        elif k == "tc_subtypes":
            got = {r.service: list(r.tc_subtypes) for r in cov.services if r.n_tc}
            want = {int(a): list(b) for a, b in v.items()}
            res.checks.append(Check("TC subtypes per service (Appendix A Table A.1)", got == want, key="fsw.check.tc_subtypes", detail=
                                    "equal" if got == want else f"{got}"))
        elif k == "findings":
            got = sorted(f.id for f in cov.findings)
            res.checks.append(Check("findings", got == sorted(v), key="fsw.check.findings", detail=f"{got}"))
        else:
            got = t.get(k)
            res.checks.append(Check(f"{k} = {v}", got == v, key="fsw.check.equals", kw={"what": k, "value": v}, detail=f"{got}"))
    res.data["findings_text"] = [f.text for f in cov.findings]
    return res


RUNNERS = {"sched": run_sched, "inversion": run_inversion, "dictdiff": run_dictdiff, "pus_coverage": run_pus}


def run_case(path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    schema = str(_read(Path(path)).get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.fsw_kit.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not an fsw_kit case")
