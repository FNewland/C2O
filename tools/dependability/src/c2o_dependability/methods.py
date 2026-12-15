"""Method register: which benchmarks cover which method (TOOL_MAP principle 6).

A method is "benchmarked" when at least one benchmark file covering it exists (and, in the
validation report, passes); otherwise its outputs are labelled "engineering estimate" and may
not close a verification item. Results list the methods they used with this status.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from ._core import bench

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"

# method id -> (description, benchmark ids that cover it)
METHODS: dict[str, tuple[str, tuple[str, ...]]] = {
    "supply_range": ("unit input voltage range against the bus voltage range (interval comparison; "
                     "a finding, no margin rule)", ("supply-range-closed-form",)),
    "rbd": ("series, parallel and k-of-n blocks, one-shots, exponential life",
            ("d1-wheels-series-0p941", "d1-wheels-3of4-0p9977", "d4-eosat1-mission-r3y-0p830295")),
    "standby": ("cold standby with dormant ratio and coverage (closed form n = 2, Markov chain n > 2)",
                ("standby-d0-erlang-n3", "standby-d1-equals-hot", "d4-obc-cold-pair-0p999167")),
    "ccf_beta": ("beta-factor common cause on redundant groups", ("d4-star-hot-beta005-u0p00332",)),
    "life_weibull": ("Weibull life law (reliability, median)", ("gsfc-weibull-median-vs-km-110d",
                                                                 "d4-gsfc-weibull-r1y-0p251")),
    "importance": ("Birnbaum, improvement potential, criticality importance", ("importance-series-birnbaum",)),
    "fta_cut_sets": ("minimal cut sets by top-down expansion with absorption",
                     ("fta-vote-2of3-cut-sets", "nasa-fth-pressure-tank-cut-sets", "d4-command-link-cut-sets-7")),
    "fta_exact": ("exact top-event probability (Shannon decomposition on repeated events)",
                  ("fta-vote-2of3-exact", "d4-command-link-static-exact")),
    "fta_importance": ("basic-event importance (Fussell-Vesely, Birnbaum, RAW)",
                       ("nasa-fth-pressure-tank-importance-k2", "nasa-fth-pressure-tank-importance-t")),
    "fmeca_scoring": ("ECSS-Q-ST-30-02C severity, probability and criticality numbers, critical items",
                      ("ecss-fmeca-hand-rows-6", "d4-eosat1-fmeca-critical-17")),
    "partscount": ("parts-count sum of N lambda pi", ("partscount-closed-form", "d4-tier2-chain-r3y-0p646")),
    "derating": ("stress ratio against a derating table, minimum rating, junction temperature",
                 ("eee-inst-002-ceramic-100v-60v", "eee-inst-002-tantalum-90c-0p40", "ecss-ceramic-95c-0p52",
                  "d4-eosat1-ceramic-56p7v")),
    "uncertainty_mc": ("Monte Carlo of R(t) under lognormal rate uncertainty (error factor)",
                       ("uncertainty-single-unit-q05", "uncertainty-single-unit-median")),
}


@lru_cache(maxsize=1)
def benchmark_ids(directory: Path = BENCH_DIR) -> frozenset[str]:
    return frozenset(b.id for b in bench.load_dir(directory)) if directory.is_dir() else frozenset()


def status_text(method: str) -> str:
    ids = METHODS[method][1]
    have = benchmark_ids()
    return "benchmarked" if any(i in have for i in ids) else "engineering estimate"


def table(results=None) -> list[tuple[str, str, str, str]]:
    """(method, description, benchmarks, status); with results, a method passes only if all
    of its benchmarks ran and passed."""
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
