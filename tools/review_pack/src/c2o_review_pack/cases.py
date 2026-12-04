"""Command implementations: each returns a :class:`Result` (tables, checks, data, NUMBERS rows).

``build`` is in :mod:`pack`; these are the single-subject commands (``evm``, ``risks``,
``items``, ``stale``, ``gates``) and the schema dispatcher ``run``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__
from . import evm as _evm
from . import gates as _gates
from . import items as _items
from . import risks as _risks
from . import stale as _stale
from ._core import i18n, numbers
from .render import num



def t(key: str, lang: str | None = None, **kw) -> str:
    return i18n.t(f"review_pack.{key}", lang, **kw)


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class Result:
    kind: str
    title: str
    data: dict
    rows: list = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


def _row(res: Result, label, value, unit, inputs, check, kind="calculated", basis=""):
    res.rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                      inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


# ------------------------------------------------------------------ evm
def run_evm(path, month: float | None = None, lang: str | None = None) -> Result:
    case = _evm.load_evm(path, month)
    e = _evm.evaluate(case)
    i, u = e["indicators"], case.unit
    res = Result("evm", t("title.evm", lang, title=case.title, month=num(case.status, "g")), e)
    rows = [[k, num(i[k], f), u if un else ""] for k, f, un in (
        ("bac", ".2f", 1), ("pv", ".2f", 1), ("ev", ".2f", 1), ("ac", ".2f", 1), ("cv", "+.2f", 1), ("sv", "+.2f", 1),
        ("cpi", ".4f", 0), ("spi", ".4f", 0), ("eac_cpi", ".2f", 1), ("eac_budget", ".2f", 1),
        ("eac_composite", ".2f", 1), ("vac", "+.2f", 1), ("tcpi_bac", ".4f", 0))]
    if "tcpi_eac" in i:
        rows.append(["tcpi_eac", num(i["tcpi_eac"], ".4f"), ""])
    rows.append(["forecast_spi", num(e["forecast_spi_months"], ".2f"), t("unit.months", lang)])
    if "earned_schedule" in e:
        es = e["earned_schedule"]
        rows += [["es", num(es["es"], ".3f"), t("unit.months", lang)], ["sv_t", num(es["sv_t"], "+.3f"), t("unit.months", lang)],
                 ["spi_t", num(es["spi_t"], ".4f"), ""], ["ieac_t", num(es["ieac_t"], ".2f"), t("unit.months", lang)]]
    res.tables.append(("indicators", [t("col.quantity", lang), t("col.value", lang), t("col.unit", lang)], rows))
    if any("cpi" in x for x in e["elements"]):
        res.tables.append(("elements", ["WBS", t("col.element", lang), "BAC", "PV", "EV", "AC", "CV", "SV", "CPI", "SPI"],
                           [[x["wbs"], x["name"], num(x["bac"]), num(x.get("pv")), num(x.get("ev")), num(x.get("ac")),
                             num(x.get("cv"), "+.2f"), num(x.get("sv"), "+.2f"), num(x.get("cpi"), ".3f"),
                             num(x.get("spi"), ".3f")] for x in e["elements"]]))
    inp = {"bac": case.bac, "pv": case.pv, "ev": case.ev, "ac": case.ac, "T": case.duration, "t": case.status}
    chk = f"AC + (BAC - EV)/CPI - BAC/CPI = {e['identity_check']:.1e}"
    kind = "estimated" if case.kind == "assumed" else "calculated"
    for k in ("cpi", "spi", "eac_cpi", "eac_budget", "eac_composite", "vac", "tcpi_bac"):
        _row(res, f"{case.title}: {k.upper()}", i[k], "-" if k in ("cpi", "spi", "tcpi_bac") else u, inp, chk, kind,
             case.basis)
    res.checks.append(Check(t("evm.identity", lang), e["identity_check"] < 1e-9 * max(1.0, case.bac), chk))
    return res


# ------------------------------------------------------------------ risks
def run_risks(path, review: str | None = None, lang: str | None = None) -> Result:
    reg = _risks.load_register(path)
    a = _risks.assess(reg, review)
    res = Result("risks", t("title.risks", lang, title=reg.title or Path(path).name, review=review or "-"), a)
    head = [t("col.id", lang), "L", "C", t("col.score", lang), t("col.band", lang)]
    if reg.compare:
        head.append(reg.compare.id)
    rows = []
    for x in a["rows"]:
        r = [x["id"], x["likelihood"], x["consequence"], x["score"], x["band"]]
        if reg.compare:
            r.append(f"{x['compare_cell']} {x['compare_band']}")
        rows.append(r)
    res.tables.append(("risks", head, rows))
    res.tables.append(("counts", [t("col.band", lang), t("col.value", lang)],
                       [[k, v] for k, v in a["counts"].items()] + [[t("risks.sum", lang), a["sum_of_scores"]]]))
    res.checks.append(Check(t("risks.no_blocking", lang), not a["blocking"], ", ".join(a["blocking"]) or "-"))
    _row(res, f"{reg.title or 'risk register'}: sum of scores at {review or 'latest'}", a["sum_of_scores"], "-",
         [(x["id"], x["likelihood"], x["consequence"]) for x in a["rows"]], f"{a['n']} risks, {reg.scheme.id}")
    return res


# ------------------------------------------------------------------ items
def run_items(paths, review: str | None = None, lang: str | None = None) -> Result:
    s = _items.load_items(paths)
    sm = _items.summary(s, review)
    res = Result("items", t("title.items", lang, review=review or "-"), sm)
    res.tables.append(("by_type", [t("col.type", lang), t("items.listed", lang), t("items.open", lang),
                                   t("items.open_major", lang), t("items.open_ids", lang)],
                       [[k, d["listed"], d["open"], d["open_major"], ", ".join(d["open_ids"]) or "-"]
                        for k, d in sm["by_type"].items()]))
    for ty in sm["tallies"]:
        rows = [[k, v] for k, v in ty.items() if isinstance(v, int)]
        for rv, d in (ty.get("open_by_review") or {}).items():
            rows.append([t("tally.open_at", lang, review=rv), f"{d['open']} (major {d['open_major']})"])
        res.tables.append((f"tally {ty['type']}", [t("col.quantity", lang), t("col.value", lang)], rows))
    return res


# ------------------------------------------------------------------ stale
def run_stale(manifest, eosat1_root=None, evidence=None, vcd=None, lang: str | None = None) -> Result:
    m = _stale.load_manifest(manifest)
    ev, lines = [], []
    if evidence or vcd:
        from c2o_se_trace import model
        if evidence:
            ev = model.load_evidence(evidence)
        if vcd:
            lines = (model.load_vcd(vcd)[0] if model.file_schema(vcd) == model.VCD_SCHEMA
                     else model.lines_from_requirements(model.load_requirements(vcd)))
    rows = _stale.check(m, eosat1_root, ev, lines)
    res = Result("stale", t("title.stale", lang, root=str(_stale.config_root_of(m, eosat1_root).name)), {"results": rows})
    res.tables.append(("results", [t("col.id", lang), t("col.status", lang), t("col.changed", lang),
                                   t("col.requirements", lang)],
                       [[r["id"], t(f"stale.{r['status']}", lang), ", ".join(r["changed"] + r["missing_inputs"]) or "-",
                         ", ".join(r["requirements"]) or "-"] for r in rows]))
    bad = _stale.stale_rows(rows)
    res.checks.append(Check(t("stale.none", lang), not bad,
                            ", ".join(f"{r['id']} ({', '.join(r['requirements'])})" for r in bad) or f"{len(rows)} current"))
    return res


# ------------------------------------------------------------------ gates
def run_gates(path, lang: str | None = None) -> Result:
    g = _gates.load_gate(path)
    ev = _gates.evaluate(g, {"review": g.review})
    res = Result("gates", t("title.gates", lang, review=g.review, title=g.title or g.source), ev)
    res.tables.append(("criteria", [t("col.id", lang), t("col.criterion", lang), t("col.priority", lang),
                                    t("col.status", lang), t("col.evidence", lang)],
                       [[r["id"], r["question"], r["priority"], r["status"] + (f" ({r['auto']})" if r["auto"] else ""),
                         r["evidence"] or "-"] for r in ev["rows"]]))
    res.notes.append(t("gates.manual_only", lang, outcome=ev["outcome"]))
    return res


SCHEMAS = {"c2o.review_pack.evm/1": "evm", "c2o.review_pack.risks/1": "risks",
           "c2o.review_pack.items/1": "items", "c2o.ait_kit.ncr_log/1": "items",
           "c2o.review_pack.results/1": "stale", "c2o.review_pack.gates/1": "gates",
           "c2o.review_pack.pack/1": "build"}


def schema_of(path) -> str:
    d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    s = d.get("schema") if isinstance(d, dict) else None
    if s not in SCHEMAS:
        raise ValueError(f"{path}: schema {s!r} is not a review_pack input ({sorted(SCHEMAS)})")
    return SCHEMAS[s]
