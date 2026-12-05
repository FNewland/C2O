"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.harness.case/1``  a whole harness: units, connectors, nets (PDM lines and RF feeds
  built from the EOSAT-1 configuration, the rest from the file), trunk routing, rules.
  Produces the ICD, pin allocation, wiring list, gauge, drop, derating, mass, grounding
  checks, AIT test tables and the WireViz input.
* ``c2o.harness.lines/1`` the PDM lines alone with given one-way lengths, as books/S3
  Table 10.2 and books/D4 Table 13.4 tabulate them (drop and loss per gauge, trip ratios,
  bundle derating).

Quantities are strings with units (``"0.35 m"``, ``"60 degC"``, ``"1 %"``) or
``{eosat1: <file.yaml:key>}`` references; a bare number for a length or temperature is
refused.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import TOOL, __version__, aittests, lines, qty, wire
from ._core import casefile, i18n, numbers
from .analysis import Check, analyse, finding_text
from .model import ModelError, build

CASE = "c2o.harness.case/1"
LINES = "c2o.harness.lines/1"


class CaseError(ValueError):
    pass


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    findings: list[dict] = field(default_factory=list)
    harness: Any = None
    analysis: Any = None
    ait: dict | None = None
    flags: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks if c.fail)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": c.name(), "passed": c.passed, "detail": c.detail(),
                            "sets_exit_status": c.fail} for c in self.checks],
                "findings": [{"id": f["id"], "text": finding_text(f)} for f in self.findings], "flags": self.flags, "result": self.data}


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


def _resolve(raw, cfg, key=""):
    """Replace ``{eosat1: ref}`` by the value as a string with its SI unit (so the unit
    check of ``qty.parse`` still applies) or, for lists and unitless values, the value."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        if cfg is None:
            raise CaseError(f"{key}: EOSAT-1 reference without a configuration")
        v = cfg.resolve(str(raw["eosat1"]))
        if isinstance(v.v, (int, float)) and not isinstance(v.v, bool) and v.unit:
            return f"{float(v.v)!r} {v.unit}"
        return v.v
    if isinstance(raw, dict):
        return {k: _resolve(x, cfg, f"{key}.{k}" if key else k) for k, x in raw.items()}
    if isinstance(raw, list):
        return [_resolve(x, cfg, f"{key}[{i}]") for i, x in enumerate(raw)]
    return raw


def _cfg(eosat1_root, needed: bool):
    if not needed:
        return None
    from c2o_core import eosat1
    return eosat1.load(eosat1_root) if eosat1_root else eosat1.load()


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind,
                                  basis=basis))


def _expected(res: CaseResult, flat: dict, spec: dict | None):
    for name, want in (spec or {}).items():
        if isinstance(want, dict):
            val, tol, src = float(want["value"]), float(want.get("tol", 0.0)), want.get("source", "")
        else:
            val, tol, src = float(want), 0.0, ""
        got = flat.get(name)
        ok = got is not None and abs(float(got) - val) <= tol + 1e-12
        res.checks.append(Check("expected", ok, {"name": name, "got": "-" if got is None else
                                                 f"{float(got):.6g}", "want": f"{val:g}", "tol": f"{tol:g}",
                                                 "src": src}))


# ================================================================== c2o.harness.case/1
CASE_KEYS = {"title", "note", "source", "eosat1", "units", "nets", "routing", "rules", "checks",
             "expected"}


def run_harness(path: str | Path, eosat1_root=None) -> CaseResult:
    path = Path(path)
    raw = _read(path)
    cfg = _cfg(eosat1_root, bool(raw.get("eosat1")) or _has_ref(raw) or any(
        "geometry" in u for u in raw.get("units") or []))
    casefile.load_case(path, CASE, CASE_KEYS, eosat1=cfg)       # schema and unknown keys
    doc = _resolve(raw, cfg)
    try:
        h = build(doc, cfg)
    except ModelError as exc:
        raise CaseError(f"{path}: {exc}") from exc
    chk = doc.get("checks") or {}
    unknown = set(chk) - {"trip_coordination", "mass_max"}
    if unknown:
        raise CaseError(f"{path}: checks: unknown keys {sorted(unknown)}")
    a = analyse(h, fail_trip=chk.get("trip_coordination", "fail") == "fail")
    ait = aittests.tables(h)
    res = CaseResult("harness", doc.get("title", path.stem), {}, harness=h, analysis=a, ait=ait)
    res.checks = list(a.checks)
    res.findings = list(a.findings)
    if chk.get("mass_max"):
        mmax = qty.parse(chk["mass_max"], "mass")
        res.checks.append(Check("mass", a.mass["total_kg"] <= mmax,
                                {"m": f"{a.mass['total_kg']:.3f}", "max": f"{mmax:.3f}"}))
    lang = None
    # ---------------- tables
    icd = []
    for n in h.nets.values():
        ends = " -> ".join(n.ends)
        icd.append([n.id, n.type, ends, n.cls, f"{n.current_A:.3f}", "-" if n.trip_A is None else f"{n.trip_A:g}",
                    n.multiplicity, "yes" if n.twisted else "no", "yes" if n.shielded else "no", n.source])
    res.tables.append(("icd", ["net", "type", "ends", "class", "i_worst_A", "trip_A", "contacts_per_role",
                               "twisted", "shielded", "source"], icd))
    conn_rows = []
    for ref, al in h.allocations.items():
        c = h.conn(ref)
        conn_rows.append([ref, c.family.name, al.size, len(al.pins), al.spare, len(al.keepout),
                          "ok" if al.ok else "; ".join(i18n.t(f"harness.pb.{k}", None, **kw)
                                                       for k, kw in al.problems)])
    res.tables.append(("connectors", ["connector", "family", "contacts", "used", "spare", "keepout", "status"],
                       conn_rows))
    pin_rows = []
    for ref, al in h.allocations.items():
        for p in range(1, al.size + 1):
            if p in al.pins:
                pin_rows.append([ref, p, al.pins[p][0], al.pins[p][1]])
            elif p in al.keepout:
                pin_rows.append([ref, p, "-", "keep-out (6.11.3a)"])
    res.tables.append(("pins", ["connector", "pin", "net", "role"], pin_rows))
    wl = wiring_list(h)
    res.tables.append(("wiring", ["wire", "net", "role", "from", "to", "awg", "colour", "length_m",
                                  "bundle_n", "pair_shield"], wl))
    nr = []
    for n in h.nets.values():
        x = a.nets[n.id]
        nr.append([n.id, x.awg if x.awg else "coax", x.governs, f"{x.length_m:.3f}",
                   f"{x.worst_wire_A:.3f}", "-" if x.derated_A is None else f"{x.derated_A:.2f}", x.n_bundle,
                   "-" if x.drop_V is None else f"{x.drop_V*1e3:.1f}",
                   "-" if x.drop_alloc_V is None else f"{x.drop_alloc_V*1e3:.0f}",
                   f"{x.loss_W*1e3:.2f}", "-" if x.loss_db is None else f"{x.loss_db:.2f}",
                   "-" if x.trip_A is None else f"{x.trip_A:g}"])
    res.tables.append(("nets", ["net", "awg", "governs", "length_m", "i_wire_A", "derated_A", "bundle_n",
                                "drop_mV", "alloc_mV", "loss_mW", "loss_dB", "trip_A"], nr))
    m = a.mass
    res.tables.append(("mass", ["item", "kg"], [[k, f"{v:.4f}"] for k, v in m.items()
                                                 if isinstance(v, float)]))
    edges = [[f"{e[0]}-{e[1]}", n] for e, n in sorted(h.edge_count.items())]
    res.tables.append(("bundles", ["edge", "conductors"], edges))
    # ---------------- data
    res.data = {"totals": a.totals, "mass": m, "nets": {k: _netdict(v) for k, v in a.nets.items()},
                "connectors": {ref: {"family": h.conn(ref).family.name, "contacts": al.size,
                                     "used": len(al.pins), "spare": al.spare, "keepout": sorted(al.keepout)}
                               for ref, al in h.allocations.items()},
                "ait_counts": ait["counts"], "dwv_V": ait["dwv_V"], "dwv_form": ait["dwv_form"],
                "rules": {"standard": h.rules.standard, "wire_rating_c": h.rules.wire_rating_c,
                          "harness_temp_c": h.rules.harness_temp_K - 273.15,
                          "contact_standard": h.rules.contact_standard},
                "provenance": h.provenance}
    if any(c.family.statuses.get("dwv") == "C" for u in h.units.values() for c in u.connectors):
        res.flags.append("[TO CONFIRM] a connector rating of status C is used")
    # ---------------- NUMBERS rows
    inp = {"case": raw}
    _row(res.rows, "Harness conductors / shields / connectors",
         f"{a.totals['conductors']} / {a.totals['shields']} / {a.totals['connectors']}", "", inp,
         "count of the wiring list")
    _row(res.rows, "Harness conductor length, total", a.totals["wire_length_m"], "m", inp,
         "sum of routed lengths; WireViz BOM total is the second route")
    _row(res.rows, "Harness mass, total", m["total_kg"], "kg", inp,
         "conductor mass checked against NIST HB100 Table 12", kind="estimated", basis=m["basis"])
    for n in h.nets.values():
        x = a.nets[n.id]
        if x.drop_V is not None:
            _row(res.rows, f"{n.id} round-trip drop ({x.awg} AWG, {h.rules.harness_temp_K-273.15:.0f} C)",
                 x.drop_V * 1e3, "mV", inp, f"I R' 2L by hand; allocation {x.drop_alloc_V*1e3:.0f} mV")
        if x.loss_db is not None:
            _row(res.rows, f"{n.id} feed loss", x.loss_db, "dB", inp, "alpha L + 2 x connector loss",
                 kind="estimated", basis="coax loss per metre and connector loss are books/S8 assumptions")
    _row(res.rows, "Harness DWV test level", ait["dwv_V"], "V " + ait["dwv_form"], inp,
         "least of NASA-STD-8739.4A 18.3.4a and the datasheet DWVs")
    _expected(res, flatten(res), doc.get("expected"))
    return res


def _netdict(x) -> dict:
    return {"awg": x.awg, "governs": x.governs, "length_m": x.length_m, "drop_V": x.drop_V,
            "drop_alloc_V": x.drop_alloc_V, "loss_W": x.loss_W, "derated_A": x.derated_A,
            "worst_wire_A": x.worst_wire_A, "n_bundle": x.n_bundle, "trip_A": x.trip_A,
            "trip_over_derated": x.trip_over_derated, "loss_db": x.loss_db,
            "capacitance_F": x.capacitance_F, "notes": x.notes}


def wiring_list(h) -> list[list]:
    out = []
    for c in h.conductors:
        n = h.nets[c.net]
        tag = []
        if n.twisted and not c.coax:
            tag.append("TP")
        if n.shielded:
            tag.append("coax" if c.coax else "S")
        out.append([c.id, c.net, c.role, f"{c.a[0]}.{c.a[1]}:{c.a[2]}", f"{c.b[0]}.{c.b[1]}:{c.b[2]}",
                    c.awg if c.awg else "coax", c.colour, f"{c.length_m:.3f}", c.n_bundle, "/".join(tag) or "-"])
    return out


def flatten(res: CaseResult) -> dict:
    """Quantity names usable in ``expected:``."""
    d = res.data
    flat = {}
    if res.kind == "harness":
        for k, v in d["totals"].items():
            flat[f"totals.{k}"] = v
        for k, v in d["mass"].items():
            if isinstance(v, float):
                flat[f"mass.{k}"] = v
        for n, x in d["nets"].items():
            for k in ("awg", "length_m", "derated_A", "worst_wire_A", "n_bundle", "loss_db"):
                if x.get(k) is not None:
                    flat[f"{n}.{k}"] = x[k]
            if x.get("drop_V") is not None:
                flat[f"{n}.drop_mV"] = x["drop_V"] * 1e3
        for k, v in d["ait_counts"].items():
            flat[f"ait.{k}"] = v
        flat["ait.dwv_V"] = d["dwv_V"]
    else:
        for name, x in d["lines"].items():
            for k, v in x.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    flat[f"{name}.{k}"] = v
        for k, v in d["totals"].items():
            flat[k] = v
        for k, v in d.get("bundle", {}).items():
            if isinstance(v, (int, float)):
                flat[f"bundle.{k}"] = v
    return flat


# ================================================================== c2o.harness.lines/1
LINES_KEYS = {"title", "note", "source", "lines", "current_model", "aocs_power", "bus", "lengths",
              "length", "awg", "harness_temp", "drop_allocation", "bundle", "checks", "expected",
              "awg_diameter", "line_overrides"}


def run_lines(path: str | Path, eosat1_root=None) -> CaseResult:
    path = Path(path)
    raw = _read(path)
    use_cfg = raw.get("lines", "eosat1") == "eosat1"
    cfg = _cfg(eosat1_root, use_cfg or _has_ref(raw))
    casefile.load_case(path, LINES, LINES_KEYS, eosat1=cfg)
    doc = _resolve(raw, cfg)
    model = doc.get("current_model", "d4")
    if use_cfg:
        ovr = {}
        for k, x in (doc.get("line_overrides") or {}).items():
            ovr[k] = {"power_w": qty.opt(x, "power", "power"), "trip_A": qty.opt(x, "trip", "current"),
                      "source": str(x.get("source", "case line_overrides"))}
        lns = lines.eosat1_lines(cfg, model, doc.get("aocs_power", "line"), overrides=ovr)
        b = lines.bus(cfg)
        v_min = b.v_min
    else:
        bs = doc.get("bus") or {}
        v_min = qty.parse(bs["v_min"], "voltage")
        lns = []
        for x in doc["lines"]:
            p = qty.parse(x["power"], "power")
            v = qty.opt(x, "v_worst", "voltage", v_min)
            tr = qty.opt(x, "trip", "current")
            lns.append(lines.Line(x["name"], x.get("type", "power"), p, True, tr, None, v, p / v,
                                  p / lines.REF_V, "case"))
    T = qty.opt(doc, "harness_temp", "temperature", "20 degC")
    gauges = [int(g) for g in doc.get("awg", [28, 26, 24])]
    rounded = doc.get("awg_diameter", "astm") == "astm"
    alloc = qty.opt(doc, "drop_allocation", "dimensionless", 0.01) * v_min
    if "lengths" in doc:
        L = {k: qty.parse(v, "length") for k, v in doc["lengths"].items()}
    else:
        one = qty.parse(doc.get("length", "0.5 m"), "length")
        L = {ln.name: one for ln in lns}
    res = CaseResult("lines", doc.get("title", path.stem), {})
    out = {}
    tot = {f"total_loss_W_awg{g}": 0.0 for g in gauges}
    rows_t = []
    for ln in lns:
        if ln.name not in L:
            raise CaseError(f"{path}: no length for line {ln.name!r}")
        r = {"power_W": ln.power_w, "v_worst_V": ln.v_worst, "current_A": ln.current_A,
             "current_ref_A": ln.current_ref_A, "length_m": L[ln.name]}
        if ln.trip_A:
            r.update({"trip_A": ln.trip_A, "trip_over_ref": ln.trip_ratio_ref,
                      "trip_over_worst": ln.trip_ratio_worst})
        row = [ln.name, f"{L[ln.name]:.2f}", f"{ln.power_w:g}", f"{ln.v_worst:.1f}", f"{ln.current_A:.3f}",
               f"{ln.current_ref_A:.3f}", "-" if not ln.trip_A else f"{ln.trip_A:.2f}",
               "-" if not ln.trip_A else f"{ln.trip_ratio_ref:.2f}",
               "-" if not ln.trip_A else f"{ln.trip_ratio_worst:.2f}"]
        for g in gauges:
            R = 2 * L[ln.name] * wire.resistance_per_m(g, T, rounded=rounded)
            r[f"drop_mV_awg{g}"] = ln.current_A * R * 1e3
            r[f"loss_mW_awg{g}"] = ln.current_A ** 2 * R * 1e3
            tot[f"total_loss_W_awg{g}"] += ln.current_A ** 2 * R
            row.append(f"{r[f'drop_mV_awg{g}']:.1f}")
        out[ln.name] = r
        rows_t.append(row)
    res.tables.append(("lines", ["line", "length_m", "power_W", "v_worst_V", "i_worst_A", "i_28V_A", "trip_A",
                                 "trip_over_i28", "trip_over_worst"] + [f"drop_mV_awg{g}" for g in gauges],
                       rows_t))
    temps = [293.15] if abs(T - 293.15) < 1e-9 else [293.15, T]
    res.tables.append(("resistance", ["awg"] + [f"mohm_per_m_{t-273.15:.0f}C" for t in temps],
                       [[g] + [f"{wire.resistance_per_m(g, t, rounded=rounded)*1e3:.1f}" for t in temps]
                        for g in gauges]))
    totals = dict(tot)
    totals["drop_allocation_V"] = alloc
    worst = max((r[f"drop_mV_awg{max(gauges)}"] for r in out.values()), default=0.0)
    totals["worst_drop_mV_thinnest"] = worst
    res.checks.append(Check("drop_all", worst <= alloc * 1e3 + 1e-9,
                            {"worst": f"{worst:.1f}", "alloc": f"{alloc*1e3:.0f}", "awg": max(gauges)}))
    bundle = {}
    bspec = doc.get("bundle")
    if bspec:
        n_b = int(bspec.get("n", 1))
        awg = int(bspec.get("awg", 24))
        std = bspec.get("standard", "msfc")
        brow = []
        for rating in bspec.get("ratings_c", [200]):
            d = wire.derated_current(awg, n_b, std, float(rating))
            bundle[f"derated_A_{int(rating)}C"] = d.current_A
            over = [ln.name for ln in lns if ln.trip_A and ln.trip_A > d.current_A + 1e-12]
            bundle[f"trips_above_{int(rating)}C"] = over
            worst_load = max(ln.current_A for ln in lns)
            bundle[f"worst_load_over_{int(rating)}C"] = worst_load / d.current_A
            brow.append([f"{awg} AWG, N = {n_b}, {int(rating)} C", f"{d.single_A:g}", f"{d.bundle_factor:.3f}",
                         f"{d.rating_factor:g}", f"{d.current_A:.3f}", ", ".join(over) or "-"])
            fail = (doc.get("checks") or {}).get("trip_coordination", "report") == "fail"
            res.checks.append(Check("trips_wire", not over,
                                    {"rating": int(rating), "lines": ", ".join(over) or "-",
                                     "der": f"{d.current_A:.2f}", "clause": d.clause}, fail=fail))
        res.tables.append(("bundle", ["case", "single_A", "bundle_factor", "rating_factor", "derated_A",
                                      "trips_above"], brow))
    res.data = {"current_model": model, "harness_temp_c": T - 273.15,
                "awg_diameter": "astm" if rounded else "formula", "lines": out, "totals": totals,
                "bundle": bundle}
    inp = {"case": raw}
    for name, r in out.items():
        _row(res.rows, f"{name}: worst-case current ({model})", r["current_A"], "A", inp, "P/V by hand")
    for k, v in tot.items():
        _row(res.rows, k.replace("_", " "), v, "W", inp, "sum of I^2 R")
    _expected(res, flatten(res), doc.get("expected"))
    return res


RUNNERS = {"case": run_harness, "lines": run_lines}


def run_case(path: str | Path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    schema = str(_read(Path(path)).get("schema", ""))
    if schema == CASE:
        return run_harness(path, eosat1_root)
    if schema == LINES:
        return run_lines(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a harness case")
