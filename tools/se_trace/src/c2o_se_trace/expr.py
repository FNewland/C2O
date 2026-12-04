"""A small, safe arithmetic evaluator for derived configuration traces.

A trace may derive the value it checks from several configuration keys, for example the
delta-V capability of SR-DV-001::

    derive: "mean(isp_bol, isp_eol) * g0 * log((dry + mp) / dry)"
    refs: {dry: subsystems/prop.yaml:sc_dry_mass_kg, mp: subsystems/prop.yaml:propellant_mass_kg,
           isp_bol: subsystems/prop.yaml:isp_bol_s, isp_eol: subsystems/prop.yaml:isp_eol_s}

Only numbers, strings, names bound by ``refs``/``raw_refs`` or the constants below, the
operators + - * / ** and unary minus, comparisons are refused, and calls to the functions in
:data:`FUNCTIONS`. Anything else (attributes, subscripts, lambdas, imports) is refused, so a
requirement file cannot run code.
"""
from __future__ import annotations

import ast
import math
import operator
import re
from typing import Any

from ._core import g0

CONSTANTS = {"g0": g0, "pi": math.pi, "e": math.e}


def _pluck(items, key):
    return [x[key] for x in items]


def _o1_field(text, name):
    """A field of an O1 numbers.json power-profile string, e.g. ``"gen 45.1 / load 26.5 / ..."``."""
    for part in str(text).split("/"):
        bits = part.split()
        if len(bits) >= 2 and bits[0] == name:
            return float(bits[1])
    raise ValueError(f"no field {name!r} in {text!r}")


def rocket_dv(isp_s, m0, mf, eta=1.0):
    """Ideal rocket equation: delta-V = Isp eta g0 ln(m0 / mf) (SI)."""
    return isp_s * eta * g0 * math.log(m0 / mf)


def rocket_propellant(dv, isp_s, m_final, eta=1.0):
    """Propellant for ``dv`` ending at mass ``m_final``: m_f (exp(dv / (Isp eta g0)) - 1)."""
    return m_final * (math.exp(dv / (isp_s * eta * g0)) - 1.0)


def _first_number(text):
    m = re.search(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", str(text))
    if not m:
        raise ValueError(f"no number in {text!r}")
    return float(m.group(0))


FUNCTIONS = {
    "log": math.log, "ln": math.log, "log10": math.log10, "exp": math.exp, "sqrt": math.sqrt,
    "abs": abs, "min": min, "max": max, "sum": sum, "len": len, "float": float,
    "mean": lambda *a: (sum(a[0]) / len(a[0])) if len(a) == 1 and isinstance(a[0], (list, tuple)) else sum(a) / len(a),
    "tan": math.tan, "sin": math.sin, "cos": math.cos, "atan": math.atan, "radians": math.radians,
    "degrees": math.degrees, "pluck": _pluck, "rocket_dv": rocket_dv, "rocket_propellant": rocket_propellant, "o1_field": _o1_field, "first_number": _first_number,
}
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.Mod: operator.mod}
_UN = {ast.USub: operator.neg, ast.UAdd: operator.pos}


class ExprError(ValueError):
    pass


def evaluate(expr: str, names: dict[str, Any]) -> Any:
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ExprError(f"cannot parse {expr!r}: {e.msg}") from None
    env = dict(CONSTANTS)
    env.update(names)

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float, str)):
            return n.value
        if isinstance(n, ast.Name):
            if n.id not in env:
                raise ExprError(f"{expr!r}: unknown name {n.id!r} (bind it in refs or raw_refs)")
            return env[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in _BIN:
            return _BIN[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _UN:
            return _UN[type(n.op)](ev(n.operand))
        if isinstance(n, (ast.List, ast.Tuple)):
            return [ev(x) for x in n.elts]
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FUNCTIONS \
                and not n.keywords:
            return FUNCTIONS[n.func.id](*[ev(a) for a in n.args])
        raise ExprError(f"{expr!r}: {type(n).__name__} is not allowed in a derivation")

    return ev(tree)
