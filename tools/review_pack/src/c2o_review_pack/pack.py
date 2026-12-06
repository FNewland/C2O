"""Assemble a review data pack from the controlled files of a project (books/D2 Appendix D).

``c2o.review_pack.pack/1`` (paths relative to the pack file)::

    project: EOSAT-1
    review: PDR
    baseline: d2-pdr-2024-07-15        # configuration tag the pack is built on (a label)
    date: 2024-07-15                    # printed in the pack; no clock is read
    phase: B                            # optional: margin phase (default from the review)
    gates: gates_pdr.yaml               # c2o.review_pack.gates/1
    requirements: ../req/               # se_trace requirement files, or
    requirement_status: {n: 205, ...}   # counts of a data set kept elsewhere
    vcd: vcd.yaml                       # se_trace VCD or requirement files
    evidence: [evidence.yaml]
    vcd_at: AR                          # default: the review
    budgets: [mass.yaml, power.yaml]    # se_trace budget files
    risks: risks.yaml
    items: [rids.yaml, ncrs.yaml]
    rid_closure: {tau_minor: 6, tau_major: 14, horizon: 35, unit: weeks}
    evm: evm.yaml
    results: results.yaml               # results manifest for the stale list
    eosat1: ../../sim/configs/eosat1    # configuration root (default: the checkout's)

Everything is computed from these files; the pack holds no clock time and no absolute path, so
an unchanged baseline rebuilds byte for byte (D2 Appendix D, case D-8).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from . import TOOL, __version__
from . import evm as _evm
from . import gates as _gates
from . import items as _items
from . import margins as _margins
from . import risks as _risks
from . import stale as _stale
from .reviews import canonical, info, margin_phase

PACK_SCHEMA = "c2o.review_pack.pack/1"
PACK_KEYS = {"schema", "project", "review", "baseline", "date", "phase", "title", "note", "gates",
             "requirements", "requirement_status", "vcd", "evidence", "vcd_at", "vcd_stages", "budgets",
             "risks", "items", "rid_closure", "evm", "evm_month", "results", "eosat1", "fail_on"}
REQ_STATUS_KEYS = {"n", "by_level", "sr", "sr_without_child", "without_method", "tbd", "tbc", "source",
                   "kind", "basis"}
FAIL_ON = ("budgets", "stale", "outcome")


class PackError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class Pack:
    project: str
    review: str
    baseline: str
    date: str
    phase: str
    title: str
    sections: dict = field(default_factory=dict)
    checks: list[Check] = field(default_factory=list)
    inputs: list[tuple[str, str]] = field(default_factory=list)       # (relative path, sha256)
    assumptions: list[str] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    note: str = ""
    item_set: Any = None

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def inputs_sha(self) -> str:
        return hashlib.sha256("".join(f"{p} {s}\n" for p, s in self.inputs).encode()).hexdigest()

    def as_dict(self) -> dict:
        return {"kind": "pack", "tool": TOOL, "version": __version__, "project": self.project,
                "review": self.review, "baseline": self.baseline, "date": self.date, "phase": self.phase,
                "title": self.title, "passed": self.passed, "inputs_sha": self.inputs_sha,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "inputs": [{"file": p, "sha256": s} for p, s in self.inputs],
                "assumptions": self.assumptions, "findings": self.findings, "result": self.sections}


def _paths(v) -> list[str]:
    if v is None:
        return []
    return [str(x) for x in (v if isinstance(v, list) else [v])]


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _rel(p: Path, base: Path) -> str:
    try:
        return Path(p).resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        import os
        return Path(os.path.relpath(Path(p).resolve(), base.resolve())).as_posix()


def requirement_metrics(spec: dict | None = None, reqs=None, review: str | None = None) -> dict:
    """Requirement status metrics, from counts (``requirement_status``) or from se_trace records."""
    if reqs is not None:
        from c2o_se_trace import graph
        s = graph.structure(reqs)
        sys_ = [r for r in reqs if r.level == "system"]
        with_child = [r for r in sys_ if s.children.get(r.id)]
        tbx = graph.tbx_register(reqs, (review,) if review else ())
        n_open_tbx = tbx["open_at"][review] if review else sum(1 for i in tbx["items"] if i["closed_at"] == "open")
        return {"n": s.n, "by_level": dict(s.by_level), "sr_allocated_pct": 100.0 * len(with_child) / len(sys_) if sys_ else None,
                "method_pct": s.method_pct, "upward_pct": s.upward_pct, "downward_pct": s.downward_pct,
                "verification_pct": s.verification_pct, "orphans": list(s.orphans), "widows": list(s.widows),
                "no_method": list(s.no_method), "tbx_open": n_open_tbx,
                "tbx_pct": 100.0 * n_open_tbx / s.n if s.n else 0.0, "source": "se_trace requirement files"}
    bad = set(spec) - REQ_STATUS_KEYS
    if bad:
        raise PackError(f"requirement_status: unknown keys {sorted(bad)}")
    n = int(spec["n"])
    by = {str(k): int(v) for k, v in (spec.get("by_level") or {}).items()}
    if by and sum(by.values()) != n:
        raise PackError(f"requirement_status: by_level sums to {sum(by.values())}, n is {n}")
    sr = int(spec.get("sr", by.get("SR", 0)))
    out = {"n": n, "by_level": by, "source": str(spec.get("source", ""))}
    if sr and "sr_without_child" in spec:
        out["sr_allocated_pct"] = 100.0 * (sr - int(spec["sr_without_child"])) / sr
    if "without_method" in spec:
        out["method_pct"] = 100.0 * (n - int(spec["without_method"])) / n
    tbd, tbc = int(spec.get("tbd", 0)), int(spec.get("tbc", 0))
    out.update(tbd=tbd, tbc=tbc, tbx_open=tbd + tbc, tbx_pct=100.0 * (tbd + tbc) / n)
    return out


def _cfg(root):
    try:
        # T1's loader adds the D2 former-propulsion overlay its EOSAT-1 budget files reference
        from c2o_se_trace.cases import load_config
        return load_config(root)
    except Exception:  # noqa: BLE001 - a pack without configuration references still builds
        return None


def build(path: str | Path, eosat1_root: str | Path | None = None, review: str | None = None,
          lang: str | None = None) -> Pack:
    """Build the pack described by a ``c2o.review_pack.pack/1`` file (texts in ``lang``)."""
    from ._core import i18n

    def T(key, **kw):
        return i18n.t(f"review_pack.{key}", lang, **kw)
    path = Path(path)
    base = path.parent
    doc = without_meta(yaml.safe_load(path.read_text(encoding="utf-8")))
    if not isinstance(doc, dict) or doc.get("schema") != PACK_SCHEMA:
        raise PackError(f"{path}: schema must be {PACK_SCHEMA}")
    bad = set(doc) - PACK_KEYS
    if bad:
        raise PackError(f"{path}: unknown keys {sorted(bad)}")
    rv = canonical(review or doc.get("review", ""))
    phase = str(doc.get("phase") or margin_phase(rv))
    pk = Pack(project=str(doc.get("project", "")), review=rv, baseline=str(doc.get("baseline", "")),
              date=str(doc.get("date", "")), phase=phase, title=str(doc.get("title", "")),
              note=str(doc.get("note", "")))
    fail_on = _paths(doc.get("fail_on")) or list(FAIL_ON)
    bad = set(fail_on) - set(FAIL_ON)
    if bad:
        raise PackError(f"{path}: fail_on takes {FAIL_ON}")
    used: list[Path] = [path]

    def p(x: str) -> Path:
        q = (base / x)
        if not q.exists():
            raise PackError(f"{path}: {x} not found")
        used.append(q)
        return q

    root = eosat1_root or (base / doc["eosat1"] if doc.get("eosat1") else None)
    S = pk.sections
    S["review"] = dict(info(rv))
    S["review"].update(name=T(f"review.{rv}.name"), objective=T(f"review.{rv}.objective"), nasa=T(f"review.{rv}.nasa"))
    ctx: dict[str, Any] = {"review": rv, "lang": lang}

    # ---------------------------------------------------------- requirements
    reqs = None
    if doc.get("requirements"):
        from c2o_se_trace import model
        rp = p(doc["requirements"])
        files = sorted(rp.glob("*.yaml")) if rp.is_dir() else [rp]
        used.extend(files)
        reqs = model.load_requirements(files)
        S["requirements"] = requirement_metrics(reqs=reqs, review=rv)
    elif doc.get("requirement_status"):
        spec = doc["requirement_status"]
        S["requirements"] = requirement_metrics(spec)
        if spec.get("kind") == "assumed":
            pk.assumptions.append(f"requirement status: {spec.get('basis', '[ASSUMPTION]')}")
    metrics = {k: v for k, v in (S.get("requirements") or {}).items() if isinstance(v, (int, float))}

    # ---------------------------------------------------------- VCD
    vcd_lines, evidence = [], []
    if doc.get("vcd"):
        from c2o_se_trace import model, vcd as svcd
        vp = p(doc["vcd"])
        if model.file_schema(vp) == model.VCD_SCHEMA:
            vcd_lines, meta = model.load_vcd(vp)
        else:
            vcd_lines = model.lines_from_requirements(model.load_requirements(vp))
            meta = {}
        for e in _paths(doc.get("evidence")):
            ep = p(e)
            used.extend(sorted(ep.glob("*.yaml")) if ep.is_dir() else [])
            evidence.extend(model.load_evidence(ep))
        at = canonical(doc.get("vcd_at") or meta.get("at") or rv)
        stages = doc.get("vcd_stages") or meta.get("stages") or svcd.DEFAULT_STAGES
        roll = svcd.rollup(vcd_lines, stages, at)
        drd, vfind = svcd.drd_rows(vcd_lines, evidence)
        pk.findings.extend(vfind)
        S["vcd"] = {"at": at, "n": roll["n"], "due": roll["due_by_at"], "closed": roll["closed_by_at"],
                    "closed_pct": roll["closed_by_at_pct"], "open_due": roll["open_due"],
                    "open_ncr": roll["open_ncr"], "open_iov": roll["open_iov"], "closed_rfd": roll["closed_rfd"],
                    "closed_rfw": roll["closed_rfw"], "closed_ops": roll["closed_ops"], "status": roll["status"],
                    "planned_cum": roll["planned_cum"], "achieved_cum": roll["achieved_cum"],
                    "lines": [{k: r[k] for k in ("id", "methods", "level_stage", "status", "compliance", "documents")}
                              for r in drd]}
        ctx["vcd"] = roll
        metrics["vcd_closed_pct"] = roll["closed_by_at_pct"]

    # ---------------------------------------------------------- budgets
    cfg = None
    if doc.get("budgets"):
        cfg = _cfg(root)
        bps = [p(x) for x in _paths(doc["budgets"])]
        m = _margins.evaluate(bps, rv, phase, cfg, lang)
        S["margins"] = m["rows"]
        pk.findings.extend(m["findings"])
        ctx["budget_checks"] = m["checks"]
        if "budgets" in fail_on:
            for name, ok, det in m["checks"]:
                pk.checks.append(Check(T("check.margin", name=name, review=rv), ok, det))

    # ---------------------------------------------------------- risks
    if doc.get("risks"):
        reg = _risks.load_register(p(doc["risks"]))
        a = _risks.assess(reg, rv)
        a["compare_scheme"] = reg.compare.id if reg.compare else ""
        a["scheme_name"] = reg.scheme.name
        S["risks"] = a
        ctx["risks"] = a
        ctx["blocking_bands"] = reg.scheme.blocking
        if reg.assumed:
            pk.assumptions.append(f"risk register: {reg.assumed}")
        metrics["sum_of_risk_scores"] = a["sum_of_scores"]

    # ---------------------------------------------------------- open items
    iset = None
    if doc.get("items"):
        iset = _items.load_items([p(x) for x in _paths(doc["items"])])
        S["items"] = _items.summary(iset, rv)
        S["items"]["records"] = [{"id": i.id, "type": i.type, "severity": i.severity, "status": i.status,
                                  "review": i.review, "closed_at": i.closed_at, "title": i.title,
                                  "requirements": i.requirements, "open": bool(i.open_at(rv))}
                                 for i in iset.items if i.open_at(rv) is not None]
        pk.assumptions.extend(f"open items: {x}" for x in iset.assumed)
        ctx["items"] = iset
        pk.item_set = iset
        rc = doc.get("rid_closure")
        if rc:
            bad = set(rc) - {"tau_minor", "tau_major", "horizon", "unit"}
            if bad:
                raise PackError(f"rid_closure: unknown keys {sorted(bad)}")
            rid = next((t for t in S["items"]["tallies"] if t["type"] == "RID"), None)
            if rid is None:
                raise PackError("rid_closure needs a RID tally")
            groups = [(rid["with_action"] - rid["major"], float(rc["tau_minor"])), (rid["major"], float(rc["tau_major"]))]
            h = float(rc["horizon"])
            S["rid_closure"] = {"unit": str(rc.get("unit", "weeks")), "horizon": h,
                                "actions_minor": groups[0][0], "actions_major": groups[1][0],
                                "tau_minor": groups[0][1], "tau_major": groups[1][1],
                                "expected_open": _items.expected_open(h, groups),
                                "t90": _items.time_to_close(0.9, groups),
                                "p_major_open": _items.p_any_open(h, groups[1][0], groups[1][1])}

    # ---------------------------------------------------------- earned value
    if doc.get("evm"):
        case = _evm.load_evm(p(doc["evm"]), doc.get("evm_month"))
        S["evm"] = _evm.evaluate(case)
        if case.kind == "assumed":
            pk.assumptions.append(f"earned value: {case.basis or '[ASSUMPTION]'}")

    # ---------------------------------------------------------- results and stale list
    if doc.get("results"):
        man = _stale.load_manifest(p(doc["results"]))
        sroot = eosat1_root or (base / doc["eosat1"] if doc.get("eosat1") else None)
        rows = _stale.check(man, sroot, evidence, vcd_lines)
        S["results"] = rows
        ctx["stale"] = rows
        bad_rows = _stale.stale_rows(rows)
        if "stale" in fail_on:
            pk.checks.append(Check(T("check.stale"), not bad_rows,
                                   ", ".join(f"{r['id']} {r['status']} ({', '.join(r['requirements'])})"
                                             for r in bad_rows) or T("check.stale_ok", n=len(rows))))

    # ---------------------------------------------------------- gate criteria and outcome
    ctx["metrics"] = metrics
    S["metrics"] = metrics
    if doc.get("gates"):
        g = _gates.load_gate(p(doc["gates"]))
        if g.review != rv:
            raise PackError(f"{doc['gates']}: criteria are for {g.review}, the pack is a {rv}")
        ev = _gates.evaluate(g, ctx)
        ev["title"], ev["source"] = g.title, g.source
        S["gates"] = ev
        known = {i.id for i in iset.items} if iset else set()
        for c in g.criteria:
            if c.disposition and c.disposition not in known:
                pk.findings.append(T("finding.disposition", id=c.id, disp=c.disposition))
        if "outcome" in fail_on:
            pk.checks.append(Check(T("check.outcome"), ev["outcome"] in ("GO", "GO WITH ACTIONS"),
                                   T("check.outcome_detail", outcome=ev["outcome"], fail=ev["must_fail"],
                                     part=ev["must_partial"], open=ev["must_open"])))

    pk.inputs = sorted({(_rel(q, base), _sha256(q)) for q in used if q.is_file()})
    return pk


def numbers_rows(pk: Pack) -> list:
    """NUMBERS.md rows of the pack's computed numbers, dated with the pack date (not the clock)."""
    from ._core import numbers
    rows = []
    when = pk.date or pk.baseline or "-"

    def add(label, value, unit, check, kind="calculated", basis=""):
        rows.append(numbers.NumberRow(value=value, unit=unit, label=f"{pk.project} {pk.review} {label}", tool=TOOL,
                                      version=__version__, inputs_sha=pk.inputs_sha, check=check, kind=kind,
                                      basis=basis, when=when))
    S = pk.sections
    for m in S.get("margins", []):
        if m["kind"] == "allocation":
            add(f"{m['budget']} margin ({m['policy']})", m["margin_pct"], "%", "c2o_se_trace budgets; see se_trace VALIDATION")
        else:
            add(f"{m['budget']} margin ({m['policy']})", m["margin"], m["unit"], "c2o_se_trace budgets; see se_trace VALIDATION")
    v = S.get("vcd")
    if v:
        add(f"VCD lines closed of those due by {v['at']}", v["closed"], "lines", f"{v['due']} due; se_trace rollup")
    r = S.get("risks")
    if r:
        add("sum of risk scores", r["sum_of_scores"], "-", f"{r['n']} risks, scheme {r['scheme']}")
    e = S.get("evm")
    if e:
        i = e["indicators"]
        chk = f"AC + (BAC - EV)/CPI - BAC/CPI = {e['identity_check']:.2e}"
        for k, u in (("cpi", "-"), ("spi", "-"), ("eac_cpi", e["unit"]), ("eac_budget", e["unit"]),
                     ("eac_composite", e["unit"]), ("vac", e["unit"]), ("tcpi_bac", "-")):
            add(f"EVM {k.upper()} at month {e['status_month']:g}", i[k], u, chk)
        add("EVM forecast T/SPI", e["forecast_spi_months"], "months", "T / SPI")
        if "earned_schedule" in e:
            add("earned schedule ES", e["earned_schedule"]["es"], "months", "PV(ES) = EV")
            add("forecast by earned schedule", e["earned_schedule"]["ieac_t"], "months", "T / SPI(t)")
    c = S.get("rid_closure")
    if c:
        add(f"expected open RID actions after {c['horizon']:g} {c['unit']}", c["expected_open"], "actions",
            "exponential closure model; Monte Carlo in the tests", kind="estimated",
            basis="engineering estimate: planning closure times")
    g = S.get("gates")
    if g:
        add("board outcome", g["outcome"], "-", f"must-pass failed {g['must_fail']}, partial {g['must_partial']}")
    return rows


def write_pack(pk: Pack, out_dir: str | Path, lang: str | None = None, html: bool = True) -> list[Path]:
    """pack.md, pack.html, pack.json, rid_sheet.csv, NUMBERS.md and SHA256SUMS in out_dir."""
    import json
    from . import render
    from ._core import numbers
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    md = render.markdown(pk, lang)
    files = {"pack.md": md,
             "pack.json": json.dumps(pk.as_dict(), indent=1, sort_keys=False, default=str) + "\n",
             "rid_sheet.csv": render.rid_sheet(pk, pk.item_set, lang)}
    if html:
        files["pack.html"] = render.to_html(md, pk.title or f"{pk.project} {pk.review}", lang)
    written = []
    for name, text in files.items():
        f = out / name
        f.write_text(text, encoding="utf-8", newline="\n")
        written.append(f)
    nm = numbers.write_numbers_md(numbers_rows(pk), out / "NUMBERS.md", append=False,
                                  title=f"{pk.project} {pk.review} data pack numbers")
    written.append(nm)
    sums = "".join(f"{_sha256(f)}  {f.name}\n" for f in sorted(written, key=lambda x: x.name))
    (out / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")
    written.append(out / "SHA256SUMS")
    return written
