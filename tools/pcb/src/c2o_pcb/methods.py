"""Method register: which benchmarks cover which method (TOOL_MAP principle 6).

A method is "benchmarked" when at least one benchmark file in ``benchmarks/`` covers it;
otherwise its outputs are labelled "engineering estimate", its NUMBERS rows are of kind
``estimated`` and it may not close a verification item.
"""
from __future__ import annotations

from pathlib import Path

from ._core import bench

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"

# method id -> (description, benchmark ids that cover it)
METHODS: dict[str, tuple[str, tuple[str, ...]]] = {
    "copper_resistance": ("IACS copper resistivity with temperature; trace, sheet and via resistance",
                          ("nbs-hb100-sheet-1oz", "s6-p13-3-via-1p078")),
    "trace_ipc2221": ("IPC-2221 chart fit I = k dT^0.44 A^0.725 (external, internal)",
                      ("ipc2221-external-50x2mil-3p73", "ipc2221-internal-50x2mil-1p86")),
    "trace_brooks_adam": ("Brooks-Adam fits to IPC-2152 data (external, internal, vacuum)",
                          ("brooks-adam-external-2oz-100mil-10a", "brooks-adam-internal-2oz-100mil-10a")),
    "impedance_microstrip": ("surface microstrip, Hammerstad-Jensen 1980 with thickness",
                             ("adi-mt094-microstrip-50",)),
    "impedance_stripline": ("stripline, Cohn exact (t = 0), Wheeler 1978 (t > 0), offset by parallel halves",
                            ("adi-mt094-stripline-50",)),
    "impedance_pair": ("edge-coupled differential pairs, IPC-2141 approximations", ()),
    "power_tree": ("rail currents, converter and series losses, design current per net",
                   ("s6-we13-2-ldo-3p46", "s6-we13-2-buck-2p49", "d4-pdm-input-24v-3p21",
                    "d4-t10-2-prop-0p536")),
    "derating": ("ECSS-Q-ST-30-11C Rev.2 and EEE-INST-002 load ratios and junction limits",
                 ("d4-h5-ceramic-63v-0p54", "d4-eee-ceramic-selected-63v", "d4-ecss-ceramic-95c-65p4",
                  "d4-ina226-cm-0p944")),
    "spreading": ("copper heat spreading on a clamped board (closed forms and finite volumes)", ()),
    "via_field": ("thermal resistance of a via field under a part", ()),
}


def benchmark_ids(directory: Path = BENCH_DIR) -> set[str]:
    return {b.id for b in bench.load_dir(directory)} if directory.is_dir() else set()


def status(method: str, available: set[str] | None = None) -> str:
    ids = METHODS[method][1]
    have = benchmark_ids() if available is None else available
    return "benchmarked" if any(i in have for i in ids) else "engineering estimate"


def table(results=None) -> list[tuple[str, str, str, str]]:
    """(method, description, benchmarks, status); with bench results a method passes only if
    all its benchmarks ran and passed."""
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
