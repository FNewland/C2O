"""The view for a tool or case kind that has no adapter of its own yet.

Drawn from what every tool returns, with no knowledge of the tool:

* verdict tiles from the design checks (the checks that compare a value with a limit; checks
  that only reproduce a published number stay in the checks table), failing ones first;
* "how much of each limit is used": every check written ``value vs limit``, ``value >= limit``,
  ``value <= limit`` or ``value / limit`` as a bar in percent of its own limit;
* a step sequence when the tool reports steps (software-in-the-loop runs);
* up to two of the tool's tables as bars (a name column and its first numeric column).

A tool gets a view of its own by adding ``adapters/<tool>.py``.
"""
from __future__ import annotations

import re

from ._h import K, num, panel, raw, tile

_N = r"[+\-−]?(?:\d+\.?\d*|\.\d+)(?:[eE][+\-]?\d+)?"
_PAIR = re.compile(rf"({_N})\s*([^\d\s<>=/]*?)\s*(vs|>=|<=|≥|≤|/)\s*({_N})\s*([^\s,;()]*)")
_KEY = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)+$")
SKIP = ("reproduces", "reproduced", "matches the expected", "expected ", "equals the", "agree")
MAX_TILES, MAX_ROWS = 6, 30


def _f(s):
    return float(s.replace("−", "-"))


def parse_check(c):
    """(value, limit, cmp, unit) of a check, or None when its detail is not 'value against limit'."""
    m = _PAIR.search(c.get("detail", ""))
    if not m:
        return None
    v, lim, op = _f(m.group(1)), _f(m.group(4)), m.group(3)
    unit = (m.group(5) or m.group(2) or "").strip(".")
    if op in (">=", "≥"):
        cmp = ">="
    elif op in ("<=", "≤"):
        cmp = "<="
    else:                                   # "vs" and "/": read the direction from the outcome
        cmp = ("<=" if v <= lim else ">=") if c.get("passed") else (">=" if v <= lim else "<=")
    if unit.lower() in ("at", "for", "of", "in", "on", "to", "and", "with", "from", "per"):
        unit = ""                              # a word of the sentence after the limit, not a unit
    return v, lim, cmp, unit if re.fullmatch(r"[A-Za-zµ°%²³/·\-^0-9]{0,12}", unit) else ""


def _design_checks(r):
    out = []
    for c in r.get("checks") or []:
        name = c.get("name") or c.get("detail") or ""          # a tool whose check names did not render
        if name and not any(s in name.lower() for s in SKIP):
            out.append(dict(c, name=name))
    return out


def _table_bars(t, pid):
    head, rows = t.get("head") or [], t.get("rows") or []
    if not (2 <= len(rows) <= MAX_ROWS) or len(head) < 2:
        return None
    if any(_KEY.match(str(h)) for h in head) or str(head[0]).lower() in ("quantity", "item", "parameter"):
        return None
    labels = [str(row[0]) for row in rows]
    if any(num(x) is not None and re.fullmatch(_N, x.strip()) for x in labels) or len(set(labels)) < len(labels):
        if len(head) < 3:
            return None
        labels = [f"{row[0]} · {row[1]}" for row in rows]           # two name columns (case, item)
        if len(set(labels)) < len(labels):
            return None
        first = 2
    else:
        first = 1
    for j in range(first, len(head)):
        vals = [num(row[j]) if len(row) > j and re.match(rf"^\s*{_N}", str(row[j])) else None for row in rows]
        if sum(v is not None for v in vals) >= max(2, 0.8 * len(rows)):
            pos = [v for v in vals if v is not None]
            log = min(pos) > 0 and max(pos) / min(pos) > 1000
            return panel("bars", pid, K("viz.gen.table_title", t=raw(t.get("name", "")), c=raw(head[j])),
                         say="viz.gen.table_say", unit="", x={"label": raw(head[j])}, scale="log" if log else "linear",
                         items=[{"name": raw(lb), "value": v} for lb, v in zip(labels, vals) if v is not None])
    return None


def detail_text(d) -> str:
    """A check detail as words: a Python mapping or list printed by a tool ("{'apid': 1, 'crc_ok': True}")
    becomes "apid 1, crc_ok yes"; anything else is returned as it is."""
    import ast
    d = "" if d is None else str(d)
    t = d.strip()
    if not (t[:1] in "{[" and t[-1:] in "}]"):
        return d
    try:
        v = ast.literal_eval(t)
    except (ValueError, SyntaxError):
        return d
    word = lambda x: "yes" if x is True else "no" if x is False else str(x)  # noqa: E731
    if isinstance(v, dict):
        return ", ".join(f"{k} {word(x)}" for k, x in v.items())
    if isinstance(v, (list, tuple)):
        return ", ".join(word(x) for x in v)
    return d


def adapt(r):
    checks = _design_checks(r)
    parsed = [(c, parse_check(c)) for c in checks]
    verdicts = []
    for c, p in sorted(parsed, key=lambda cp: cp[0]["passed"])[:MAX_TILES]:
        st = "pass" if c["passed"] else "fail"
        if p:
            verdicts.append(tile(raw(c["name"]), p[0], p[3], p[1], p[2], st=st))
        else:
            verdicts.append(tile(raw(c["name"]), None, st=st, text=raw(detail_text(c.get("detail") or ""))))
    panels = []
    used = [(c, p) for c, p in parsed if p and p[1] not in (0, 0.0)]
    if len(used) >= 2:
        items = [{"name": raw(c["name"]), "value": 100.0 * p[0] / p[1], "limit": 100.0, "cmp": "≥" if p[2] == ">=" else "≤",
                  "status": "pass" if c["passed"] else "fail", "note": raw(c.get("detail", ""))} for c, p in used[:MAX_ROWS]]
        hi = max(it["value"] for it in items)
        lo = min(it["value"] for it in items)
        panels.append(panel("bars", "gen-limits", "viz.gen.limits_title", say="viz.gen.limits_say", unit="%",
                            x={"label": "viz.gen.share", "unit": "%"}, items=items, limit_label="viz.gen.its_limit",
                            scale="log" if lo > 0 and hi / lo > 2000 else "linear"))
    by_name = {c["name"]: c["passed"] for c in r.get("checks") or []}
    for t in r.get("tables") or []:
        if str(t.get("name", "")).lower().startswith("steps") and t.get("rows"):
            items = []
            for i, row in enumerate(t["rows"][:60]):
                ok = by_name.get(str(row[0]))
                items.append({"name": raw(row[0]), "start": float(i), "end": float(i + 1),
                              "status": None if ok is None else ("pass" if ok else "fail")})
            panels.append(panel("gantt", "gen-steps", K("viz.gen.steps_title", t=raw(t["name"])), say="viz.gen.steps_say",
                                unit="", x={"label": "viz.gen.step_no"}, items=items))
            break
    n = 0
    for t in r.get("tables") or []:
        if n >= 2:
            break
        p = _table_bars(t, f"gen-table-{n + 1}")
        if p:
            panels.append(p)
            n += 1
    if not verdicts and not panels:
        return None
    return {"verdicts": verdicts, "panels": panels}


def with_generic(r, panels, verdicts=()):
    """A tool's own panels first, then the generic tiles and panels (for adapters that draw one
    or two pictures of their own and leave the rest to the generic view)."""
    g = adapt(r) or {"verdicts": [], "panels": []}
    import json
    own = {json.dumps(t.get("label"), sort_keys=True) for t in verdicts}
    extra = [t for t in g["verdicts"] if json.dumps(t.get("label"), sort_keys=True) not in own]
    return {"verdicts": list(verdicts) + extra[: max(0, MAX_TILES - len(verdicts))],
            "panels": list(panels) + g["panels"]}
