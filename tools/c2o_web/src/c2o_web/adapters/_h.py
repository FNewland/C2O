"""Small builders shared by the adapters (view-spec pieces, number parsing, thinning)."""
from __future__ import annotations

import math
import re

MAX_POINTS = 600
_NUM = re.compile(r"[+\-−]?(?:\d+\.?\d*|\.\d+)(?:[eE][+\-]?\d+)?")


def K(key: str, **kw) -> dict:
    """A catalogue sentence with numbers, translated in the page."""
    return {"k": key, "kw": kw}


def raw(s) -> dict:
    """Words from the tool or the case (node names, stations): shown as they are."""
    return {"raw": "" if s is None else str(s)}


def num(v):
    """A float from a number or from the first number in a text ('45.67 (day 343)')."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(v) else None
    if isinstance(v, str):
        m = _NUM.search(v.replace("−", "-"))
        if m:
            try:
                return float(m.group(0).replace("−", "-"))
            except ValueError:
                return None
    return None


def get(d, *path, default=None):
    for p in path:
        if isinstance(d, dict) and p in d:
            d = d[p]
        elif isinstance(d, list) and isinstance(p, int) and -len(d) <= p < len(d):
            d = d[p]
        else:
            return default
    return d


def status(value, limit, cmp=">="):
    if value is None or limit is None:
        return "info"
    ok = value >= limit if cmp == ">=" else value <= limit
    return "pass" if ok else "fail"


def tile(label, value, unit="", limit=None, cmp=">=", say=None, digits=None, st=None, text=None) -> dict:
    t = {"label": label, "value": value, "unit": unit, "status": st or status(value, limit, cmp)}
    if limit is not None:
        t["limit"], t["cmp"] = limit, ("≥" if cmp == ">=" else "≤")
    if say is not None:
        t["say"] = say
    if digits is not None:
        t["digits"] = digits
    if text is not None:
        t["text"] = text
    return t


def thin(xs, ys_list, n=MAX_POINTS):
    """Every k-th point (and the last) so each series has at most n points."""
    m = len(xs)
    if m <= n:
        return list(xs), [list(y) for y in ys_list]
    step = math.ceil(m / n)
    idx = list(range(0, m, step))
    if idx[-1] != m - 1:
        idx.append(m - 1)
    return [xs[i] for i in idx], [[y[i] for i in idx] for y in ys_list]


def series(name, xs, ys, **kw) -> dict:
    x2, (y2,) = thin([num(v) for v in xs], [[num(v) for v in ys]])
    return {"name": name if isinstance(name, dict) else str(name), "x": x2, "y": y2, **kw}


def spans(t, flags, on=False):
    """[[t0, t1], ...] where flags == on (eclipse when flags are 'lit' and on=False)."""
    out, start = [], None
    for x, f in zip(t, flags):
        hit = bool(f) == on
        if hit and start is None:
            start = x
        elif not hit and start is not None:
            out.append([start, x])
            start = None
    if start is not None and t:
        out.append([start, t[-1]])
    return out


def table(r, *names):
    """The first table whose name contains one of ``names`` (case-insensitive)."""
    for t in r.get("tables") or []:
        nm = str(t.get("name", "")).lower()
        if any(n.lower() in nm for n in names):
            return t
    return None


def col(t, *names):
    """Index of the first column whose header contains one of ``names``."""
    if not t:
        return None
    for i, h in enumerate(t.get("head") or []):
        if any(n.lower() in str(h).lower() for n in names):
            return i
    return None


def check(r, *words):
    """The first check whose name contains every word (case-insensitive)."""
    for c in r.get("checks") or []:
        nm = c.get("name", "").lower()
        if all(w.lower() in nm for w in words):
            return c
    return None


def vs(c):
    """(value, limit) from a check detail written 'value ... vs limit'."""
    if not c:
        return None, None
    d = str(c.get("detail", ""))
    if " vs " not in d:
        return num(d), None
    a, b = d.split(" vs ", 1)
    nums = _NUM.findall(a.replace("−", "-"))
    return (float(nums[-1]) if nums else None), num(b)


def panel(kind, pid, title, **kw) -> dict:
    return {"type": kind, "id": pid, "title": title, **kw}


_SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(v, digits=3) -> dict:
    """A small or large number as raw text in the page's style: 4.50×10⁻³ (plain below 4 decades)."""
    v = num(v)
    if v is None:
        return {"raw": "–"}
    if v == 0 or 1e-3 <= abs(v) < 1e5:
        return {"raw": f"{v:.{digits}g}"}
    m, e = f"{v:.{digits - 1}e}".split("e")
    return {"raw": f"{m}×10{str(int(e)).translate(_SUP)}"}
