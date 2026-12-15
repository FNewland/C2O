"""Seeds: values copied from an upstream result into a downstream case file.

A seed copies one value from an approved upstream run (or from a named outside
source) into one place of a case file and keeps the source beside it
(WORKFLOW_AND_NAVIGATION.md section 2.3). The case file then carries::

    seeded_from:
      - {tool: orbenv, case: eosat1_density.yaml, output: "rho(513 km, F10.7 140)",
         value: 5.536e-13, unit: kg/m3, into: drag.rho}
    context: {phase: B, element: "1700 Propulsion", baseline: AB-1}

which c2o_web stores, shows with the run and removes from the copy the tool
runs (TOOLS_WEB.md section 11). The same rows, with ``step`` in place of
``tool``/``case``, go into a mission package's ``thread[].seeded_from``
(``c2o_core.mission``).

Reading an upstream value (:func:`read_output`) looks, in order, at the run's
``web_result.json`` (``scalars[key]``, then a path into ``result``) and at the
labels of ``out/NUMBERS.md``. A path is dotted, with ``[3]`` for a list index
and ``[name=battery]`` to pick the list item whose ``name`` is ``battery``;
a key that itself holds a dot is written ``["3yr_0.95"]``::

    nodes[name=battery].t_max_c      rows[2].margin      tid["3yr_0.95, 2.5 mm Al"].dose_rad

Writing (:func:`set_path`) uses the same path form and creates missing
mappings. :func:`apply` does both for a list of :class:`Seed` and returns the
provenance rows. Only the standard library and PyYAML are used; a tool never
imports another tool to be seeded from it.
"""
from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import yaml

SOURCE_KINDS = ("spacecdf", "eosat1", "standard", "author", "catalogue", "mission")
META_KEYS = ("context", "seeded_from")

_TOKEN = re.compile(r"""
    (?P<key>[^.\[\]]+)                     # a mapping key
  | \["(?P<qkey>[^"]+)"\]                  # ["3yr_0.95"]: a key with dots or brackets
  | \[(?P<index>-?\d+)\]                   # [3]
  | \[(?P<fk>[A-Za-z_][\w-]*)=(?P<fv>[^\]]*)\]   # [name=battery]
""", re.X)


class SeedError(ValueError):
    """A seed that cannot be read or written; the message names the path."""


def parse_path(path: str) -> list[tuple[str, Any]]:
    """``a.b[2].c[name=x]`` -> [("key","a"), ("key","b"), ("index",2), ("key","c"), ("find",("name","x"))]."""
    out: list[tuple[str, Any]] = []
    pos = 0
    s = str(path)
    while pos < len(s):
        if s[pos] == ".":
            pos += 1
            continue
        m = _TOKEN.match(s, pos)
        if not m:
            raise SeedError(f"bad path {path!r} at character {pos}")
        if m.group("key") is not None:
            out.append(("key", m.group("key")))
        elif m.group("qkey") is not None:
            out.append(("key", m.group("qkey")))
        elif m.group("index") is not None:
            out.append(("index", int(m.group("index"))))
        else:
            out.append(("find", (m.group("fk"), m.group("fv"))))
        pos = m.end()
    if not out:
        raise SeedError("empty path")
    return out


def _step(obj: Any, tok: tuple[str, Any], path: str) -> Any:
    kind, v = tok
    if kind == "key":
        if isinstance(obj, dict) and v in obj:
            return obj[v]
        raise SeedError(f"{path}: no key {v!r}")
    if kind == "index":
        if isinstance(obj, list) and -len(obj) <= v < len(obj):
            return obj[v]
        raise SeedError(f"{path}: no item [{v}]")
    k, want = v
    if isinstance(obj, list):
        for item in obj:
            if isinstance(item, dict) and str(item.get(k)) == want:
                return item
    raise SeedError(f"{path}: no item with {k} = {want!r}")


def get_path(obj: Any, path: str) -> Any:
    """The value at ``path`` in nested mappings and lists; SeedError when absent."""
    for tok in parse_path(path):
        obj = _step(obj, tok, path)
    return obj


def set_path(doc: Any, path: str, value: Any) -> None:
    """Set ``path`` in ``doc``, creating missing mappings (never list items)."""
    toks = parse_path(path)
    obj = doc
    for i, tok in enumerate(toks[:-1]):
        try:
            obj = _step(obj, tok, path)
        except SeedError:
            if tok[0] == "key" and isinstance(obj, dict):
                obj[tok[1]] = {}
                obj = obj[tok[1]]
            else:
                raise
    kind, v = toks[-1]
    if kind == "key" and isinstance(obj, dict):
        obj[v] = value
    elif kind == "index" and isinstance(obj, list) and -len(obj) <= v < len(obj):
        obj[v] = value
    else:
        raise SeedError(f"{path}: cannot set the last element")


# ---------------------------------------------------------------------- reading a run
def _numbers_rows(md: str) -> list[dict]:
    lines = [ln.strip() for ln in md.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 2:
        return []
    cells = lambda ln: [c.strip() for c in ln.strip().strip("|").split("|")]  # noqa: E731
    head = [h.lower() for h in cells(lines[0])]
    rows = []
    for ln in lines[1:]:
        if set(ln.replace("|", "").strip()) <= set("-: "):
            continue
        c = cells(ln)
        if [x.lower() for x in c] == head:
            continue
        rows.append(dict(zip(head, c)))
    return rows


def _to_number(text: Any) -> Any:
    if isinstance(text, (int, float)) and not isinstance(text, bool):
        return text
    try:
        return float(str(text).replace("−", "-").replace(",", ""))
    except ValueError:
        return text


def load_run(run_dir: str | Path) -> dict:
    """What a run folder offers to seeds: ``scalars``, ``result``, ``numbers`` (label -> row)."""
    run_dir = Path(run_dir)
    out: dict[str, Any] = {"scalars": {}, "result": {}, "numbers": {}, "dir": str(run_dir)}
    wr = run_dir / "web_result.json"
    if wr.is_file():
        try:
            doc = json.loads(wr.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise SeedError(f"{wr}: {exc}") from exc
        out["scalars"] = doc.get("scalars") or {}
        out["result"] = doc.get("result") or {}
        out["passed"] = doc.get("passed")
    for p in sorted((run_dir / "out").glob("NUMBERS*.md")) if (run_dir / "out").is_dir() else []:
        for row in _numbers_rows(p.read_text(encoding="utf-8")):
            label = row.get("label") or row.get("quantity") or next(iter(row.values()), "")
            out["numbers"].setdefault(label, row)
    return out


def read_output(run: dict | str | Path, output: str) -> tuple[Any, str | None]:
    """(value, unit or None) of one upstream output.

    ``output`` is a scalar name, a path into the result data (also written
    ``result.<path>`` or ``scalars.<name>``), or the label of a NUMBERS row.
    """
    if not isinstance(run, dict):
        run = load_run(run)
    scalars, result, numbers = run.get("scalars") or {}, run.get("result") or {}, run.get("numbers") or {}
    if output in scalars:
        return scalars[output], None
    if output in numbers:
        row = numbers[output]
        return _to_number(row.get("value")), (row.get("unit") or None)
    for root, prefix in ((scalars, "scalars."), (result, "result.")):
        if output.startswith(prefix):
            return get_path(root, output[len(prefix):]), None
    try:
        return get_path(result, output), None
    except SeedError:
        pass
    raise SeedError(f"output {output!r} is not in the run at {run.get('dir', '?')} "
                    f"(scalars: {', '.join(sorted(map(str, scalars))[:12]) or 'none'})")


# ---------------------------------------------------------------------- seeds
def sig(value: float, digits: int) -> float:
    """``value`` rounded to ``digits`` significant figures."""
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value == 0:
        return value
    return float(f"{value:.{digits}g}")


@dataclass
class Seed:
    """One value to copy.

    ``into``: path in the case file. ``step`` with ``output``: an upstream run of
    the thread; or ``source`` (``spacecdf``, ``eosat1``, ``standard``, ``author``)
    with ``output`` naming where the value is from and ``value`` giving it.
    ``scale`` and ``offset`` convert units (value * scale + offset); ``digits``
    rounds to significant figures; ``unit``, when given with ``quantity=True``,
    writes the case-file quantity string ``"<value> <unit>"``; ``transform``
    gives the form written in the case when it is more than a number or a quantity (a
    reference, a list, a value approved in place of the proposed one); the provenance row
    keeps the source value.
    """
    into: str
    output: str
    step: str | None = None
    source: str | None = None
    value: Any = None
    unit: str | None = None
    scale: float = 1.0
    offset: float = 0.0
    digits: int | None = None
    quantity: bool = False
    transform: Callable[[Any], Any] | None = field(default=None, repr=False)
    note: str | None = None
    case: str | None = None        # the upstream step's case file, when the step ran several

    @property
    def run_key(self) -> str | None:
        """Key of the upstream run in ``runs``: the step id, or ``<step>/<case file>``."""
        return f"{self.step}/{self.case}" if self.step and self.case else self.step

    def __post_init__(self):
        if bool(self.step) == bool(self.source):
            raise SeedError(f"seed into {self.into!r}: give exactly one of step and source")
        if self.source and self.source not in SOURCE_KINDS:
            raise SeedError(f"seed into {self.into!r}: source is one of {', '.join(SOURCE_KINDS)}")

    @classmethod
    def from_dict(cls, d: dict) -> "Seed":
        known = {k: d[k] for k in ("into", "output", "step", "source", "value", "unit", "scale", "offset",
                                   "digits", "quantity", "note", "case") if k in d}
        extra = set(d) - set(known)
        if extra:
            raise SeedError(f"seed into {d.get('into')!r}: unknown keys {sorted(extra)}")
        return cls(**known)


def resolve(seed: Seed, runs: dict[str, Any]) -> Any:
    """The source value of a seed after scale, offset and rounding (before ``transform``)."""
    if seed.step:
        if seed.run_key not in runs:
            raise SeedError(f"seed into {seed.into!r}: no run for {seed.run_key!r}")
        value, _unit = read_output(runs[seed.run_key], seed.output)
    else:
        value = seed.value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if seed.scale != 1.0 or seed.offset != 0.0:
            value = value * seed.scale + seed.offset
        if seed.digits is not None:
            value = sig(value, seed.digits)
    elif seed.scale != 1.0 or seed.offset != 0.0:
        raise SeedError(f"seed into {seed.into!r}: {seed.output} is not a number ({value!r})")
    return value


def apply(doc: dict, seeds: list[Seed], runs: dict[str, Any] | None = None,
          step_cases: dict[str, tuple[str, str]] | None = None) -> list[dict]:
    """Write every seed into ``doc`` (in place) and return the provenance rows.

    ``runs``: step id -> run folder (or a :func:`load_run` result); a step that ran
    several cases also offers ``<step id>/<case file>`` for seeds that name a ``case``.
    ``step_cases``: step id -> (tool, case file name), to fill the ``tool`` and
    ``case`` of the rows c2o_web shows. Each row has ``step`` or ``source``,
    ``output``, ``value``, ``unit`` (when known) and ``into``.
    """
    runs = dict(runs or {})
    cache: dict[str, dict] = {}
    rows: list[dict] = []
    for s in seeds:
        if s.step and s.run_key in runs and not isinstance(runs[s.run_key], dict):
            cache.setdefault(s.run_key, load_run(runs[s.run_key]))
        value = resolve(s, {**runs, **cache})
        if s.transform is not None:        # what is written differs from the source value the row keeps
            written = s.transform(value)
        elif s.quantity and s.unit and isinstance(value, (int, float)) and not isinstance(value, bool):
            written = f"{value:g} {s.unit}"
        else:
            written = value
        set_path(doc, s.into, written)
        row: dict[str, Any] = {"step": s.step} if s.step else {"source": s.source}
        if s.step and step_cases and s.step in step_cases:
            row["tool"], row["case"] = step_cases[s.step]
        if s.case:
            row["case"] = s.case
        row.update(output=s.output, value=value)
        if s.unit:
            row["unit"] = s.unit
        row["into"] = s.into
        if s.note:
            row["note"] = s.note
        rows.append(row)
    return rows


def case_rows(rows: list[dict]) -> list[dict]:
    """The rows in the form a case file carries (TOOLS_WEB section 11): ``tool``,
    ``case``, ``output``, ``value``, plus ``unit`` and ``into``; an outside source
    is written as ``tool: <source kind>``."""
    out = []
    for r in rows:
        c: dict[str, Any] = {"tool": r.get("tool") or r.get("source") or r.get("step")}
        if r.get("case"):
            c["case"] = r["case"]
        for k in ("output", "value", "unit", "into"):
            if r.get(k) is not None:
                c[k] = r[k]
        out.append(c)
    return out


def mission_rows(rows: list[dict]) -> list[dict]:
    """The rows in the form ``mission.yaml`` carries: ``step`` or ``source``,
    ``output``, ``value``, ``unit``, ``into``."""
    return [{k: r[k] for k in ("step", "source", "output", "value", "unit", "into") if r.get(k) is not None}
            for r in rows]


def seed_case(template: dict, seeds: list[Seed], runs: dict[str, Any] | None = None,
              step_cases: dict[str, tuple[str, str]] | None = None,
              context: dict | None = None) -> tuple[dict, list[dict]]:
    """A new case from ``template`` with the seeds applied and ``seeded_from``
    (and ``context``) set. Returns (case document, provenance rows). The
    template is not changed."""
    doc = copy.deepcopy(template)                     # keeps integer keys (FMECA severity tables)
    for k in META_KEYS:
        doc.pop(k, None)
    rows = apply(doc, seeds, runs, step_cases)
    if context:
        doc["context"] = {k: str(v) for k, v in context.items() if k in ("phase", "element", "baseline")}
    if rows:
        doc["seeded_from"] = case_rows(rows)
    return doc, rows


def strip_meta(doc: dict) -> dict:
    """The case as a tool reads it: without ``seeded_from`` and ``context``."""
    return {k: v for k, v in doc.items() if k not in META_KEYS}


def dump_case(doc: dict) -> str:
    """YAML text of a case: ``schema`` and ``title`` first, the metadata last."""
    head = {k: doc[k] for k in ("schema", "title") if k in doc}
    body = {k: v for k, v in doc.items() if k not in head and k not in META_KEYS}
    tail = {k: doc[k] for k in ("context", "seeded_from") if k in doc}
    return yaml.safe_dump({**head, **body, **tail}, sort_keys=False, allow_unicode=True, width=110)
