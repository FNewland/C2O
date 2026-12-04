"""Validation-case runner and appendix table writer (TOOL_MAP principle 6).

A benchmark file ``benchmarks/<case>.yaml``::

    schema: c2o.benchmark/1
    id: eclipse-800km-tudelft
    title: Cylindrical eclipse duration, 800 km circular, beta = 0
    method: c2o_core.orbit:eclipse_duration
    inputs: {alt_m: "800 km", beta_rad: "0 deg"}
    input_dims: {alt_m: length, beta_rad: angle}
    output_unit: min
    expected: 35.1
    tolerance: {abs: 0.05}            # or {rel: 0.01}
    citation: "..."
    url: "..."
    date_checked: 2026-12-01
    status: V                          # V confirmed, C to confirm
    note: "..."

``Benchmark.run()`` calls ``method`` with the parsed SI inputs, converts the
result to ``output_unit`` and compares with ``expected``.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

import yaml

from . import units as _u

SCHEMA = "c2o.benchmark/1"
_KEYS = {"schema", "id", "title", "method", "inputs", "input_dims", "output_unit", "expected",
         "tolerance", "citation", "url", "date_checked", "status", "note", "output_index"}


@dataclass
class Benchmark:
    id: str
    title: str
    expected: float
    tolerance: dict
    citation: str
    method: str = ""
    inputs: dict = field(default_factory=dict)
    input_dims: dict = field(default_factory=dict)
    output_unit: str = ""
    url: str = ""
    date_checked: str = ""
    status: str = "C"
    note: str = ""
    output_index: int | None = None

    @classmethod
    def from_dict(cls, d: dict) -> "Benchmark":
        if d.get("schema") != SCHEMA:
            raise ValueError(f"benchmark must start with schema: {SCHEMA}")
        unknown = set(d) - _KEYS
        if unknown:
            raise ValueError(f"benchmark {d.get('id')}: unknown keys {sorted(unknown)}")
        kw = {k: v for k, v in d.items() if k != "schema"}
        kw["date_checked"] = str(kw.get("date_checked", ""))
        return cls(**kw)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "Benchmark":
        return cls.from_dict(yaml.safe_load(Path(path).read_text(encoding="utf-8")))

    def si_inputs(self) -> dict[str, Any]:
        out = {}
        for k, v in self.inputs.items():
            dim = self.input_dims.get(k)
            out[k] = _u.parse(v, dim) if dim else v
        return out

    def _resolve(self) -> Callable:
        mod, _, attr = self.method.partition(":")
        return getattr(importlib.import_module(mod), attr)

    def run(self, case_fn: Callable[..., float] | None = None) -> "BenchResult":
        fn = case_fn or self._resolve()
        got = fn(**self.si_inputs())
        if self.output_index is not None:
            got = got[self.output_index]
        got = _u.to(float(got), self.output_unit) if self.output_unit else float(got)
        err = got - float(self.expected)
        tol_abs = self.tolerance.get("abs")
        tol_rel = self.tolerance.get("rel")
        ok = True
        if tol_abs is not None:
            ok &= abs(err) <= float(tol_abs)
        if tol_rel is not None:
            ok &= abs(err) <= float(tol_rel) * abs(float(self.expected))
        return BenchResult(self, got, err, bool(ok))


@dataclass
class BenchResult:
    case: Benchmark
    value: float
    error: float
    passed: bool

    @property
    def tolerance_text(self) -> str:
        t = self.case.tolerance
        parts = []
        if "abs" in t:
            parts.append(f"±{t['abs']} {self.case.output_unit}".strip())
        if "rel" in t:
            parts.append(f"±{100 * float(t['rel']):g} %")
        return ", ".join(parts)


def load_dir(path: str | Path) -> list[Benchmark]:
    return [Benchmark.from_yaml(p) for p in sorted(Path(path).glob("*.yaml"))]


def run(cases: Iterable[Benchmark], case_fn: Callable | None = None) -> list[BenchResult]:
    return [c.run(case_fn) for c in cases]


def report(results: Iterable[BenchResult], fmt: str = "md") -> str:
    """Validation appendix table (Markdown) or a list of dicts as YAML/JSON text."""
    results = list(results)
    if fmt == "md":
        lines = ["| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |",
                 "|---|---|---|---|---|---|"]
        for r in results:
            c = r.case
            unit = f" {c.output_unit}" if c.output_unit else ""
            src = f"{c.citation} ({c.status}, {c.date_checked})"
            if c.url:
                src += f" <{c.url}>"
            cells = [c.title, f"{c.expected:g}{unit}", f"{r.value:.6g}{unit}", r.tolerance_text,
                     "pass" if r.passed else "FAIL", src]
            lines.append("| " + " | ".join(x.replace("|", "\\|") for x in cells) + " |")
        return "\n".join(lines) + "\n"
    rows = [{"id": r.case.id, "expected": r.case.expected, "value": r.value,
             "error": r.error, "passed": r.passed, "citation": r.case.citation,
             "status": r.case.status} for r in results]
    if fmt == "json":
        import json
        return json.dumps(rows, indent=2)
    if fmt == "yaml":
        return yaml.safe_dump(rows, sort_keys=False)
    raise ValueError(f"unknown format {fmt!r}")
