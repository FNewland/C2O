"""Validation status of each method (TOOL_MAP principle 6).

A method is "validated" when every benchmark file listed for it passes; otherwise
its results carry the label "engineering estimate" and may not close a
verification item. The benchmark files live in ``tools/thermnet/benchmarks``;
a non-editable install without them reports every method as an estimate.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from ._core import bench

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"

# method -> benchmark ids that must pass
METHODS: dict[str, list[str]] = {
    "steady": ["solver-single-node-steady", "solver-heater-rise-fixed", "eosat1-h4-teq-nominal"],
    "transient.implicit": ["solver-two-node-implicit", "solver-radiative-cooling-implicit",
                           "eosat1-we63-structure-nominal"],
    "transient.explicit": ["solver-two-node-explicit", "solver-radiative-cooling-explicit"],
    "transient.bdf": ["solver-slab-k10-fo0p5", "solver-radiative-heating-time"],
    "orbit_loads": ["loads-zenith-sun-average", "loads-nadir-ir", "loads-sun-side-average",
                    "eosat1-h3-body-q-31p2"],
    "thermostat": ["eosat1-we73-battery-duty"],
    "viewfactor.closed_form": ["howell-c11-unit-squares", "howell-c14-unit-squares", "howell-c41-equal-discs",
                               "plate-sphere-nadir"],
    "mli.ideal": ["mli-ideal-n0-parallel-plates", "mli-ideal-n20"],
    "mli.lockheed": [],
    "heater.authority": ["eosat1-h5-battery-authority"],
}


@lru_cache(maxsize=None)
def passed(bench_id: str) -> bool:
    """Run one benchmark file ``benchmarks/<id>.yaml`` (cached for the process)."""
    path = BENCH_DIR / f"{bench_id}.yaml"
    if not path.is_file():
        return False
    try:
        return bench.Benchmark.from_yaml(path).run().passed
    except Exception:  # a benchmark that cannot run does not validate anything
        return False


def status(method: str) -> str:
    ids = METHODS.get(method, [])
    if not ids:
        return "engineering estimate"
    if all(passed(i) for i in ids):
        return "validated (" + ", ".join(ids) + ")"
    return "engineering estimate"


__all__ = ["METHODS", "BENCH_DIR", "passed", "status"]
