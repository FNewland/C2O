"""Field-by-field comparison of two cases of one tool, and of their key outputs.

Used by the worked-example pages: the person's case next to the example's.
Pure functions on parsed YAML and on ``runner.read_run`` results; no I/O.

A row is ``{"path", "mine", "example", "status", "delta", "rel", "unit"}`` with
``status`` one of:

    same          equal values
    close         numbers that differ by no more than the tolerance
    differs       numbers beyond the tolerance, or different text
    unit          quantities whose units cannot be converted to each other (c2o_core.units);
                  convertible units are converted to mine and the row notes ``converted_from``
    only_mine     in the person's case only
    only_example  in the example only

Tolerance: ``|a - b| <= abs_tol + rel_tol * max(|a|, |b|)`` (the mission
package's ``compare`` settings; 1 % by default).
"""
from __future__ import annotations

import math
import re

# the number never stops inside its digits ("5566.41 1/yr" is 5566.41 in 1/yr, not 5566 in ".41 1/yr")
_QTY = re.compile(r"^\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)(?![\d.])\s*(\S.*?)?\s*$")
_NOT_UNIT = re.compile(r"^[-+\d\s.,eE]+$")         # "3 4", "1.5 2": two numbers, not a quantity


def quantity(v) -> tuple[float, str] | None:
    """(number, unit) for 3, 3.5, "513 km", "-15 degC"; None for anything else."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return (float(v), "") if math.isfinite(float(v)) else None
    if isinstance(v, str):
        m = _QTY.match(v)
        if m and not (m.group(2) and _NOT_UNIT.match(m.group(2))):
            try:
                return float(m.group(1)), (m.group(2) or "").strip()
            except ValueError:
                return None
    return None


def _list_key(items: list):
    """Key name to index a list of mappings by (name, id, key) when every item has a unique one."""
    if not items or not all(isinstance(x, dict) for x in items):
        return None
    for k in ("name", "id", "key", "node", "label"):
        vals = [x.get(k) for x in items]
        if all(isinstance(v, (str, int)) for v in vals) and len(set(vals)) == len(vals):
            return k
    return None


def flatten(doc, prefix: str = "") -> dict[str, object]:
    """Dotted paths to leaf values. Lists of named mappings are indexed by name:
    ``nodes[battery].mass``; other lists of mappings or lists by position: ``levels[0]``;
    a list of plain values is one leaf (``drop: [wing_py, wing_my]``)."""
    out: dict[str, object] = {}
    if isinstance(doc, dict):
        if not doc and prefix:
            out[prefix] = {}
        for k, v in doc.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(doc, list) and doc and not any(isinstance(x, (dict, list)) for x in doc):
        out[prefix or "."] = doc                      # a list of plain values is one field
    elif isinstance(doc, list):
        if not doc and prefix:
            out[prefix] = []
        lk = _list_key(doc)
        for i, v in enumerate(doc):
            idx = str(v[lk]) if lk else str(i)
            out.update(flatten(v, f"{prefix}[{idx}]"))
    else:
        out[prefix or "."] = doc
    return out


def convert_to(value: float, unit_from: str, unit_to: str) -> float | None:
    """``value`` in ``unit_from`` expressed in ``unit_to`` (c2o_core.units), or None when either
    unit is unknown or the dimensions differ ("513000 m" -> 513.0 km; "-15 degC" -> 258.15 K)."""
    try:
        from c2o_core import units
    except ImportError:
        return None
    try:
        if units.dimension_of(unit_from) != units.dimension_of(unit_to):
            return None
        si = units.convert(value, unit_from)
        z, one = units.convert(0.0, unit_to), units.convert(1.0, unit_to)
        return (si - z) / (one - z) if one != z else None
    except (ValueError, KeyError, TypeError):
        return None


def compare_values(a, b, rel_tol: float, abs_tol: float) -> dict:
    """One row's status, difference and unit for two present values."""
    qa, qb = quantity(a), quantity(b)
    if qa is not None and qb is not None:
        (x, ua), (y, ub) = qa, qb
        converted = False
        if ua != ub:
            y2 = convert_to(y, ub, ua)
            if y2 is None:
                return {"status": "unit", "delta": None, "rel": None, "unit": f"{ua} / {ub}".strip()}
            y, converted = y2, True
        d = x - y
        big = max(abs(x), abs(y))
        rel = (d / big) if big else 0.0
        if d == 0:
            st = "same"
        elif abs(d) <= abs_tol + rel_tol * big:
            st = "close"
        else:
            st = "differs"
        row = {"status": st, "delta": d, "rel": rel, "unit": ua}
        if converted:
            row["converted_from"] = ub
        return row
    return {"status": "same" if a == b else "differs", "delta": None, "rel": None, "unit": ""}


def _fmt(v):
    if isinstance(v, list) and v:
        return "[" + ", ".join(_fmt(x) for x in v) + "]"
    if isinstance(v, float):
        return f"{v:.6g}"
    if isinstance(v, (dict, list)):
        return "{}" if isinstance(v, dict) else "[]"
    return "" if v is None else str(v)


def diff_docs(mine, example, rel_tol: float = 0.01, abs_tol: float = 1e-9,
              skip=("seeded_from", "context")) -> list[dict]:
    """Rows for every leaf of either case, in the example's order then the person's extras."""
    fm = {k: v for k, v in flatten(mine if mine is not None else {}).items() if k.split(".")[0].split("[")[0] not in skip}
    fe = {k: v for k, v in flatten(example if example is not None else {}).items() if k.split(".")[0].split("[")[0] not in skip}
    rows = []
    for path in list(fe) + [p for p in fm if p not in fe]:
        if path in fm and path in fe:
            r = compare_values(fm[path], fe[path], rel_tol, abs_tol)
        elif path in fm:
            r = {"status": "only_mine", "delta": None, "rel": None, "unit": ""}
        else:
            r = {"status": "only_example", "delta": None, "rel": None, "unit": ""}
        rows.append({"path": path, "mine": _fmt(fm.get(path)) if path in fm else None,
                     "example": _fmt(fe.get(path)) if path in fe else None, **r})
    return rows


def key_outputs(result: dict | None) -> dict[str, tuple[str, str]]:
    """label -> (value text, unit) from a read_run result: NUMBERS rows, then scalars."""
    out: dict[str, tuple[str, str]] = {}
    if not result:
        return out
    nums = result.get("numbers") or {}
    head = [h.strip().lower() for h in nums.get("head") or []]
    if head:
        il = head.index("label") if "label" in head else 0
        iv = head.index("value") if "value" in head else 1
        iu = head.index("unit") if "unit" in head else None
        for row in nums.get("rows") or []:
            if len(row) > max(il, iv):
                unit = row[iu] if iu is not None and len(row) > iu else ""
                out[row[il]] = (row[iv], "" if unit in ("-", "–") else unit)
    for k, v in (result.get("scalars") or {}).items():
        if k not in out and quantity(v) is not None:
            out[str(k)] = (_fmt(v), "")
    return out


def diff_outputs(mine: dict | None, example: dict | None, rel_tol: float = 0.01,
                 abs_tol: float = 1e-9) -> list[dict]:
    """Key outputs (numbers with units) of two runs, side by side."""
    om, oe = key_outputs(mine), key_outputs(example)
    rows = []
    for label in list(oe) + [k for k in om if k not in oe]:
        if label in om and label in oe:
            (vm, um), (ve, ue) = om[label], oe[label]
            a = f"{vm} {um}".strip()
            b = f"{ve} {ue}".strip()
            r = compare_values(a, b, rel_tol, abs_tol)
        elif label in om:
            a, b = f"{om[label][0]} {om[label][1]}".strip(), None
            r = {"status": "only_mine", "delta": None, "rel": None, "unit": om[label][1]}
        else:
            a, b = None, f"{oe[label][0]} {oe[label][1]}".strip()
            r = {"status": "only_example", "delta": None, "rel": None, "unit": oe[label][1]}
        rows.append({"path": label, "mine": a, "example": b, **r})
    return rows


def diff_checks(mine: dict | None, example: dict | None) -> list[dict]:
    """Pass/fail of each check by name."""
    cm = {c.get("name"): c.get("passed") for c in (mine or {}).get("checks") or [] if isinstance(c, dict)}
    ce = {c.get("name"): c.get("passed") for c in (example or {}).get("checks") or [] if isinstance(c, dict)}
    rows = []
    for name in list(ce) + [k for k in cm if k not in ce]:
        if name in cm and name in ce:
            st = "same" if cm[name] == ce[name] else "differs"
        else:
            st = "only_mine" if name in cm else "only_example"
        rows.append({"path": name, "mine": cm.get(name), "example": ce.get(name), "status": st})
    return rows


def counts(rows: list[dict]) -> dict[str, int]:
    out = {k: 0 for k in ("same", "close", "differs", "unit", "only_mine", "only_example")}
    for r in rows:
        out[r["status"]] = out.get(r["status"], 0) + 1
    return out
