"""Convert a card's ``**Verify:**`` line into ``tlm_check`` steps, or leave it to the operator.

Two grammars:

``strict`` (default) is the constrained form V1 Chapter 7 (Worked example 7.1,
finding V1-DR-09 option a) uses: the line starts with the parameter and its
identifier, and the criterion is followed directly by the timeout::

    `eps.bus_voltage` (0x0105) in range [28.4V, 34.0V] within 10s   -> >= 28.4, <= 34.0
    `eps.bat_soc` (0x0101) > 70% within 10s                         -> > 70
    `eps.power_gen` (0x0107) = ~0W within 30s of eclipse entry       -> == 0 (approximate: flagged)

The sim's own predicate form, a whole backtick span ``param <op> value`` with
an optional ``timeout N s``, is also accepted.

``lenient`` also accepts a parenthetical remark between the value and
``within``, and ``returns to`` / ``back to [a, b]`` as a range.

A range gives two checks (lower and upper bound). Anything else (trends such
as "decreasing at < 1.5 % per minute", prose, comparisons with an entry value)
stays an operator check, which the procedure turns into a GO/NO-GO step.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

NUM = r"[-+]?\d+(?:\.\d+)?"
UNIT = r"[A-Za-z%°]*"
_HEAD = re.compile(r"^`([a-z][a-z0-9_]*\.[a-z0-9_.]+)`\s*\((0x[0-9A-Fa-f]+)\)\s*(.*)$")
_PRED = re.compile(r"^`\s*([A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)+)\s*(==|!=|>=|<=|>|<)\s*([^\s`]+)\s*`(.*)$")
_TIMEOUT_PRED = re.compile(r"timeout\s+(\d+(?:\.\d+)?)\s*s", re.I)
_RANGE = re.compile(rf"in range \[\s*({NUM})\s*({UNIT}),\s*({NUM})\s*({UNIT})\s*\]\s*within (\d+)\s?s\b")
_CMP = re.compile(rf"(<=|>=|==|!=|<|>|=)\s*(~?)\s*({NUM})\s*({UNIT})\s*within (\d+)\s?s\b")
_RANGE_L = re.compile(rf"(?:in range|returns to|back to|to)\s*\[\s*({NUM})\s*({UNIT}),\s*({NUM})\s*({UNIT})\s*\]"
                      rf"\s*(?:\([^)]*\)\s*)?within (\d+)\s?s\b")
_CMP_L = re.compile(rf"(<=|>=|==|!=|<|>|=)\s*(~?)\s*({NUM})\s*({UNIT})\s*(?:\([^)]*\)\s*)?within (\d+)\s?s\b")
_UNIT_NORM = {"degC": "C", "°C": "C", "deg": "deg", "°": "deg"}


@dataclass
class Verify:
    text: str
    parameter: str | None = None
    param_id: int | None = None
    checks: list[dict] = field(default_factory=list)
    unit: str = ""
    approximate: bool = False
    form: str = "operator"       # range, compare, predicate, operator
    reason: str = ""

    @property
    def convertible(self) -> bool:
        return bool(self.checks)


def _num(s: str) -> float | int:
    v = float(s)
    return int(v) if v.is_integer() and "." not in s else v


def parse(text: str, grammar: str = "strict", approx_tolerance: dict | None = None) -> Verify:
    """Parse the text after ``**Verify:**``."""
    if grammar not in ("strict", "lenient"):
        raise ValueError("grammar must be 'strict' or 'lenient'")
    v = Verify(text=text)
    mp = _PRED.match(text)
    if mp:
        v.parameter, op, val, rest = mp.group(1), mp.group(2), mp.group(3), mp.group(4)
        mt = _TIMEOUT_PRED.search(rest) or re.search(r"within (\d+)\s?s\b", rest)
        try:
            value = _num(val)
        except ValueError:
            value = val
        v.checks = [{"type": "tlm_check", "parameter": v.parameter, "condition": op, "value": value,
                     "timeout_s": float(mt.group(1)) if mt else 30.0}]
        v.form = "predicate"
        return v
    mh = _HEAD.match(text)
    if not mh:
        v.reason = "no `parameter` (0xID) at the start of the line"
        return v
    v.parameter, v.param_id, rest = mh.group(1), int(mh.group(2), 16), mh.group(3)
    rng, cmp_ = (_RANGE, _CMP) if grammar == "strict" else (_RANGE_L, _CMP_L)
    mr = rng.search(rest)
    if mr:
        lo, ulo, hi, uhi, t = mr.groups()
        v.unit = ulo or uhi
        v.form = "range"
        v.checks = [_check(v.parameter, ">=", _num(lo), t), _check(v.parameter, "<=", _num(hi), t)]
        return v
    mc = cmp_.search(rest)
    if mc:
        op, approx, val, unit, t = mc.groups()
        v.unit, v.form = unit, "compare"
        op = "==" if op == "=" else op
        value = _num(val)
        if approx:
            v.approximate = True
            tol = (approx_tolerance or {}).get(v.parameter)
            if tol is not None and op == "==":
                tol = float(tol)
                v.checks = [_check(v.parameter, ">=", value - tol, t), _check(v.parameter, "<=", value + tol, t)]
                v.reason = f"approximate '~{val}' converted to a band of +-{tol:g}"
                return v
            v.reason = f"approximate '~{val}' converted literally; give approx_tolerance for {v.parameter}"
        v.checks = [_check(v.parameter, op, value, t)]
        return v
    v.reason = "criterion is not 'in range [a, b] within Ns' or '<op> value within Ns'"
    return v


def _check(param: str, op: str, value, timeout: str) -> dict:
    return {"type": "tlm_check", "parameter": param, "condition": op, "value": value,
            "timeout_s": float(timeout)}


def unit_matches(criterion_unit: str, catalogue_unit: str | None) -> bool:
    """True when the criterion's unit agrees with the catalogue (or either is absent)."""
    if not criterion_unit or not catalogue_unit:
        return True
    a = _UNIT_NORM.get(criterion_unit, criterion_unit)
    b = _UNIT_NORM.get(catalogue_unit, catalogue_unit)
    return a == b
