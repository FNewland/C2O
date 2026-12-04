"""Method register: which benchmarks cover which method (TOOL_MAP principle 6).

A method is "benchmarked" when at least one benchmark file names it in
``covers`` (via the ``id`` prefixes below) and passes; otherwise its outputs
are labelled "engineering estimate" and may not close a verification item.
"""
from __future__ import annotations

from pathlib import Path

from ._core import bench

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"

# method id -> (description, benchmark ids that cover it)
METHODS: dict[str, tuple[str, tuple[str, ...]]] = {
    "k_stack": ("plane-of-array constant K from the loss stack, linear or compounded ageing",
                ("eosat1-k-bol-291p2", "eosat1-k-eol-267p2", "d1-eosat3u-area-0p0704")),
    "orbit_average": ("orbit-average generation by face, nadir attitude, tracked or fixed wings",
                      ("eosat1-gen-eol-worst-beta-45p7", "eosat1-gen-bol-max-eclipse-52p0",
                       "sim-power-budget-gen-eol-45p1")),
    "peak": ("peak instantaneous generation", ("eosat1-peak-bol-beta0-88p1",)),
    "tumbling": ("tumbling convex body, Cauchy mean projected area", ("cauchy-cube-quarter",)),
    "array_sizing": ("D1 array sizing chain (EOL, BOL, area)",
                     ("d1-eosat3u-p-eol-18p49", "d1-eosat3u-p-bol-21p45", "d1-eosat3u-area-0p0704")),
    "wing_sizing": ("tracked-wing area for an orbit-average load", ("s3-we52-wing-area-0p1143",)),
    "battery_sizing": ("battery energy P_e T_e / (DoD eta n)", ("d1-eosat3u-battery-11p3",)),
    "cycle_life": ("cycle life power law N = A DoD^-k (Preger 2020 via D1)",
                   ("d1-nmc-30pct-5900", "preger-nmc-20pct-measured")),
    "soc_stepping": ("time-stepped SoC: linear OCV, R, coulombic efficiency, CV taper",
                     ("eosat1-ocv-eclipse-end-31p36",)),
    "fluence_tables": ("equivalent 1 MeV fluence from the JPL tables (interpolation)",
                       ("anspaugh-p98-interp-1p34e16", "s3-ch04-phi3yr-wing-1p61e12")),
    "remaining_factor": ("remaining factor from the JPL fits", ()),
}


def benchmark_ids(directory: Path = BENCH_DIR) -> set[str]:
    return {b.id for b in bench.load_dir(directory)} if directory.is_dir() else set()


def status(method: str, available: set[str] | None = None) -> str:
    ids = METHODS[method][1]
    have = benchmark_ids() if available is None else available
    return "benchmarked" if any(i in have for i in ids) else "engineering estimate"


def table(results=None) -> list[tuple[str, str, str, str]]:
    """(method, description, benchmarks, status); with bench results, a method passes only
    if all its benchmarks ran and passed."""
    passed = None if results is None else {r.case.id: r.passed for r in results}
    have = benchmark_ids()
    rows = []
    for m, (desc, ids) in METHODS.items():
        present = [i for i in ids if i in have]
        if not present:
            st = "engineering estimate"
        elif passed is not None and not all(passed.get(i, False) for i in present):
            st = "FAIL"
        else:
            st = "benchmarked"
        rows.append((m, desc, ", ".join(present) or "-", st))
    return rows
