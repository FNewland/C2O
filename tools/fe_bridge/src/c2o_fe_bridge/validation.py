"""Benchmarks and method status (TOOL_MAP principle 6).

Method families: ``modal`` (frequencies and effective masses), ``static`` (deflections and
stresses, margins) and ``random`` (base-excitation response by modal superposition). The
family of a benchmark is the first word of its ``id``. A family is ``validated`` when a
benchmark of status V (a published open source, read and confirmed) passes, ``validated [TO
CONFIRM]`` when only status-C benchmarks pass, otherwise ``engineering estimate``.

Benchmarks that need Gmsh and CalculiX are reported as skipped when the programs are absent;
the families they would validate then fall back to ``engineering estimate``.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import programs
from ._core import bench
from .bench_cases import requires

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"
FAMILIES = ("modal", "static", "random")
KIND_FAMILY = {"plate": "modal", "beam": "static", "frame6u": "modal"}
VALIDATED, TO_CONFIRM, ESTIMATE = "validated", "validated [TO CONFIRM]", "engineering estimate"


@dataclass
class Outcome:
    case: bench.Benchmark
    result: bench.BenchResult | None
    skipped: str = ""

    @property
    def passed(self) -> bool:
        return self.result is not None and self.result.passed


def family(case: bench.Benchmark) -> str:
    return case.id.split("-")[0]


def run_all(directory: str | Path = BENCH_DIR) -> list[Outcome]:
    out = []
    for c in bench.load_dir(directory):
        need = [p for p in requires(c.method) if not programs.available(p)]
        if need:
            out.append(Outcome(c, None, f"skipped: {', '.join(need)} not found"))
            continue
        try:
            out.append(Outcome(c, c.run()))
        except programs.SolverError as exc:
            if not exc.killed:
                raise
            out.append(Outcome(c, None, f"not run: the solver was stopped by the system (exit {exc.returncode})"))
    return out


@lru_cache(maxsize=1)
def outcomes() -> tuple[Outcome, ...]:
    return tuple(run_all())


@lru_cache(maxsize=None)
def status(kind: str) -> str:
    fam = KIND_FAMILY.get(kind, kind)
    rs = [o for o in outcomes() if family(o.case) == fam and o.passed]
    if any(o.case.status == "V" for o in rs):
        return VALIDATED
    if any(o.case.status == "C" for o in rs):
        return TO_CONFIRM
    return ESTIMATE


def table() -> dict[str, str]:
    return {f: status(f) for f in FAMILIES}


def report(outs: list[Outcome], fmt: str = "md") -> str:
    done = [o.result for o in outs if o.result is not None]
    if fmt != "md":
        rows = [{"id": o.case.id, "family": family(o.case), "expected": o.case.expected,
                 "value": o.result.value if o.result else None, "passed": o.passed,
                 "skipped": o.skipped, "status": o.case.status, "citation": o.case.citation}
                for o in outs]
        import json

        import yaml
        return json.dumps(rows, indent=2) if fmt == "json" else yaml.safe_dump(rows, sort_keys=False)
    text = bench.report(done, "md")
    skipped = [o for o in outs if o.result is None]
    if skipped:
        text += "\n" + "\n".join(f"- {o.case.id}: {o.skipped}" for o in skipped) + "\n"
    return text
