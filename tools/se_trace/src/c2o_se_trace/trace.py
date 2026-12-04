"""Configuration traces: each requirement names the configuration value that shows compliance.

For every ``config:`` entry of a requirement the tool reads the key (through the read-only
:mod:`c2o_core.eosat1` loader, so every value carries file, key path and git blob SHA),
applies the derivation if there is one, compares with the threshold and reports PASS or FAIL
with the value found (D2 Appendix B.3, "Configuration trace"). A FAIL makes
``c2o-se_trace trace`` exit with status 1, so the check can run on every configuration change.

Thresholds and units
--------------------
* A threshold written with a unit (``"64.1 m/s"``, ``"1800 s"``, ``"-15 degC"``) is parsed by
  :func:`c2o_core.units.parse` and compared with the SI value of the key (the loader converts
  by the key suffix: ``_kg``, ``_s``, ``_deg``, ``_mhz``...). The value is printed in the
  threshold's unit.
* A bare threshold (``8192``, ``0.295``, ``[443, 560, 665, 865]``) is compared with the value
  as written in the file.
* Derived values use SI for names bound in ``refs`` and the value as written for ``raw_refs``.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any

from . import _cfg
from ._core import units
from .expr import ExprError, evaluate
from .model import Requirement, Trace

_QTY = re.compile(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s*(\S.*?)?\s*$")
STATUS_PASS, STATUS_FAIL, STATUS_MANUAL, STATUS_NONE, STATUS_ERROR = "PASS", "FAIL", "MANUAL", "NONE", "ERROR"


@dataclass
class Threshold:
    si: Any            # SI value (float), raw object, or [lo, hi]
    unit: str          # display unit ("" for bare)
    text: str

    @property
    def has_unit(self) -> bool:
        return bool(self.unit)


def parse_threshold(x: Any) -> Threshold:
    if isinstance(x, str):
        m = _QTY.match(x)
        if m and m.group(2):
            unit = m.group(2)
            dim = units.dimension_of(unit)
            return Threshold(units.parse(x, dim), unit, x)
        if m:
            return Threshold(float(m.group(1)), "", x)
        return Threshold(x, "", x)
    if isinstance(x, list) and len(x) == 2 and all(isinstance(v, str) for v in x):
        a, b = parse_threshold(x[0]), parse_threshold(x[1])
        if a.unit != b.unit:
            raise ValueError(f"range {x}: both ends need the same unit")
        return Threshold([a.si, b.si], a.unit, f"[{x[0]}, {x[1]}]")
    return Threshold(x, "", str(x))


def _display(v: Any, unit: str) -> Any:
    if not unit:
        return v
    if isinstance(v, list):
        return [_display(x, unit) for x in v]
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return units.to(float(v), unit)
    return v


def _eq(a, b) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-12)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    return a == b


def compare(value: Any, op: str, thr: Any) -> bool:
    if op == "==":
        return _eq(value, thr)
    if op == "!=":
        return not _eq(value, thr)
    if op == "range":
        vals = value if isinstance(value, list) else [value]
        lo, hi = thr
        return min(vals) >= lo - 1e-9 * abs(lo) - 1e-12 and max(vals) <= hi + 1e-9 * abs(hi) + 1e-12
    v, t = float(value), float(thr)
    eps = 1e-12 + 1e-12 * abs(t)
    return {"<=": v <= t + eps, ">=": v >= t - eps, "<": v < t, ">": v > t}[op]


@dataclass
class TraceResult:
    requirement: str
    index: int
    kind: str
    status: str
    value: Any = None                   # in the comparison basis (SI with a unit, else raw)
    value_display: Any = None           # in the threshold's unit
    unit: str = ""
    compare: str = ""
    threshold: str = ""
    margin: float | None = None         # signed, in ``unit``: positive = requirement met with room
    sources: list[str] = field(default_factory=list)
    detail: str = ""

    def as_dict(self) -> dict:
        return {k: getattr(self, k) for k in ("requirement", "index", "kind", "status", "value_display",
                                               "unit", "compare", "threshold", "margin", "sources", "detail")}


def _margin(value, op, thr) -> float | None:
    try:
        v, t = float(value), float(thr)
    except (TypeError, ValueError):
        return None
    if op in (">=", ">"):
        return v - t
    if op in ("<=", "<"):
        return t - v
    if op == "==":
        return -abs(v - t) + 0.0
    return None


class _Src:
    def __init__(self, source, raw_unit):
        self.source, self.raw_unit, self.raw = source, raw_unit, None


def _value_of(cfg, ref: str, si: bool):
    try:
        val = cfg.get(ref)
    except units.UnitError:      # a key whose explicit unit the core lacks (see _cfg.py)
        v, src = _cfg.get(cfg, ref, si)
        return v, _Src(src, "")
    return (val.v if si else val.raw), val


def evaluate_trace(t: Trace, cfg, rid: str = "", index: int = 0) -> TraceResult:
    kind = t.kind
    res = TraceResult(rid, index, kind, STATUS_NONE, compare=t.compare)
    if kind == "none":
        return res
    if kind == "manual":
        res.status, res.detail = STATUS_MANUAL, t.manual
        return res
    try:
        thr = parse_threshold(t.threshold) if t.threshold is not None else None
        use_si = bool(thr and thr.has_unit)
        res.unit = thr.unit if thr else t.unit
        res.threshold = thr.text if thr else ""
        if kind == "config":
            value, val = _value_of(cfg, t.key, use_si)
            if use_si and val.raw_unit is None and not isinstance(val.raw, str):
                raise ValueError(f"{t.key} has no unit suffix: give a bare threshold")
            if use_si and val.raw_unit:
                try:
                    kdim = units.dimension_of(val.raw_unit)
                except units.UnitError:
                    kdim = None
                tdim = units.dimension_of(thr.unit)
                if kdim and kdim != tdim:
                    raise ValueError(f"{t.key} is a {kdim} ({val.raw_unit}); threshold {thr.text!r} is a {tdim}")
            res.sources.append(str(val.source))
        elif kind == "keys":
            vals = [_value_of(cfg, k, use_si) for k in t.keys]
            value = [v for v, _ in vals]
            res.sources += [str(x.source) for _, x in vals]
            if t.all_equal and not all(_eq(value[0], v) for v in value[1:]):
                res.status, res.value, res.value_display = STATUS_FAIL, value, _display(value, res.unit)
                res.detail = "values differ: " + ", ".join(f"{k}={v}" for k, v in zip(t.keys, value))
                return res
            if t.all_equal and t.compare != "range":
                value = value[0]
        elif kind == "number":
            val = cfg.number(t.number)
            from .expr import _first_number
            value = _first_number(val.raw)
            if use_si:
                value = units.parse(f"{value} {thr.unit}", units.dimension_of(thr.unit))
            res.sources.append(f"numbers.json: {t.number}")
        else:  # derived
            names = {}
            for name, ref in t.refs.items():
                names[name], val = _value_of(cfg, ref, True)
                res.sources.append(str(val.source))
            for name, ref in t.raw_refs.items():
                names[name], val = _value_of(cfg, ref, False)
                res.sources.append(str(val.source))
            value = evaluate(t.derive, names)
            res.detail = t.derive
        res.value = value
        res.value_display = _display(value, res.unit) if (use_si or (thr is None and t.unit)) else value
        if thr is None:
            res.status = STATUS_MANUAL
            res.detail = (res.detail + "; " if res.detail else "") + "no threshold: value reported only"
            return res
        ok = compare(value, t.compare, thr.si)
        res.status = STATUS_PASS if ok else STATUS_FAIL
        m = _margin(value, t.compare, thr.si)
        if m is not None:
            res.margin = units.to(m, thr.unit) - units.to(0.0, thr.unit) if thr.unit else m
    except (ExprError, KeyError, ValueError, TypeError, ZeroDivisionError, units.UnitError) as e:
        res.status, res.detail = STATUS_ERROR, f"{type(e).__name__}: {e}"
    return res


def evaluate_requirements(reqs: list[Requirement], cfg) -> list[TraceResult]:
    out = []
    for r in reqs:
        if not r.config:
            out.append(TraceResult(r.id, 0, "none", STATUS_NONE))
            continue
        for i, t in enumerate(r.config):
            out.append(evaluate_trace(t, cfg, r.id, i))
    return out


def requirement_status(results: list[TraceResult]) -> dict[str, str]:
    """One status per requirement: FAIL/ERROR if any trace fails, PASS if all automatic ones pass."""
    out: dict[str, str] = {}
    rank = {STATUS_ERROR: 4, STATUS_FAIL: 3, STATUS_PASS: 2, STATUS_MANUAL: 1, STATUS_NONE: 0}
    for r in results:
        cur = out.get(r.requirement)
        if cur is None or rank[r.status] > rank[cur]:
            out[r.requirement] = r.status
    return out


def flowdown_findings(reqs: list[Requirement], results: list[TraceResult]) -> list[dict]:
    """Children that pass their own trace while a parent fails its trace (D2 case B-5).

    A child can meet its own threshold and still leave the parent unmet when the child's
    threshold was derived wrongly; both are reported, with the parent's shortfall.
    """
    by_req: dict[str, list[TraceResult]] = {}
    for r in results:
        by_req.setdefault(r.requirement, []).append(r)
    st = requirement_status(results)
    out = []
    for r in reqs:
        if st.get(r.id) != STATUS_PASS:
            continue
        for p in r.parent:
            if st.get(p) == STATUS_FAIL:
                for pr in by_req[p]:
                    if pr.status == STATUS_FAIL:
                        out.append({"child": r.id, "parent": p, "parent_value": pr.value_display,
                                    "parent_threshold": pr.threshold, "unit": pr.unit,
                                    "shortfall": -pr.margin if pr.margin is not None else None})
    return out
