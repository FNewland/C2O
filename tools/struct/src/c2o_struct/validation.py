"""Method status from the benchmark files (TOOL_MAP principle 6).

A method family (``loads``, ``beam``, ``plate``, ``joint``, ``modal``, ``random``, ``sine``)
is ``validated`` when at least one benchmark of status V (a published open source, read and
confirmed) passes; ``validated [TO CONFIRM]`` when only benchmarks of status C (published,
reference not yet re-read) pass; otherwise its results are labelled ``engineering estimate``
and may not close a verification item.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from ._core import bench

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"
FAMILY_OF_MODULE = {"loads": "loads", "beam": "beam", "sections": "beam", "plate": "plate",
                    "joint": "joint", "modal": "modal", "randvib": "random", "sine": "sine"}
FAMILIES = ("loads", "beam", "plate", "joint", "modal", "random", "sine")
VALIDATED, TO_CONFIRM, ESTIMATE = "validated", "validated [TO CONFIRM]", "engineering estimate"


def family(method: str) -> str:
    mod = method.partition(":")[0].rsplit(".", 1)[-1]
    return FAMILY_OF_MODULE.get(mod, mod)


@lru_cache(maxsize=1)
def results(directory: str = str(BENCH_DIR)):
    d = Path(directory)
    if not d.is_dir():
        return ()
    return tuple(bench.run(bench.load_dir(d)))


@lru_cache(maxsize=None)
def status(fam: str) -> str:
    rs = [r for r in results() if family(r.case.method) == fam and r.passed]
    if any(r.case.status == "V" for r in rs):
        return VALIDATED
    if any(r.case.status == "C" for r in rs):
        return TO_CONFIRM
    return ESTIMATE


def table() -> dict[str, str]:
    return {f: status(f) for f in FAMILIES}
