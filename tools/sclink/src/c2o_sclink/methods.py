"""Method register: which benchmarks cover which method (TOOL_MAP principle 6).

A method is "benchmarked" when at least one benchmark file listed for it is
present and passes; otherwise its outputs are labelled "engineering estimate"
and its NUMBERS rows are of kind ``estimated``.
"""
from __future__ import annotations

from pathlib import Path

from ._core import bench

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"

# method id -> (description, benchmark ids that cover it)
METHODS: dict[str, tuple[str, tuple[str, ...]]] = {
    "geometry": ("slant range, nadir angle and Earth-central angle on a sphere",
                 ("s8-n1-slant-range-5deg-2110p8", "sim-ladder-range-5deg-2111p7")),
    "fspl": ("free-space path loss 20 log(4 pi d / lambda)", ("itu-p525-fspl-2200mhz-1000km",)),
    "budget": ("C/N0, Eb/N0 and margin of a design-control table",
               ("sim-ladder-high-troll-5deg-26p0", "s8-n2-safe-iqaluit-5deg-50p05", "s8-n4-beacon-5deg-29p1",
                "s8-n3-uplink-5deg-39p7")),
    "atm_cosec": ("atmospheric loss: zenith value, sin(30 deg)/sin(e) below 30 deg (ttc.yaml law)",
                  ("s8-atm-5deg-2p87",)),
    "atm_itu": ("ITU-R P.676 gas and P.618 rain loss (SpaceCDF reduced-order functions)", ()),
    "ber": ("uncoded BPSK/QPSK bit error rate and required Eb/N0", ("bpsk-ber-9p6db",)),
    "coding_table": ("coding gains at BER 1e-5 from CCSDS 130.1-G-3", ("ccsds-conv-rs-gain-vs-ttc-7p5",)),
    "occupied_bw": ("coded symbol rate and (1 + alpha) R_s occupied bandwidth", ("s8-s1-occupied-bw-high-99p51",)),
    "noise": ("noise figure, system temperature at two reference planes, G/T, sensitivity",
              ("s8-e5-sensitivity-124p86", "nf-3db-288p6k")),
    "antenna_temperature": ("antenna temperature of a pattern against an Earth disc and cold sky",
                            ("s8-ta-nadir-patch-245p8",)),
    "dipole": ("thin-wire dipole pattern, directivity and radiation resistance",
               ("halfwave-dipole-directivity-1p64", "halfwave-dipole-resistance-73", "short-dipole-directivity-1p5")),
    "cosq": ("cos^q forward-hemisphere patch model (S8 E2)", ("cosq-hemisphere-limit-3p01", "s8-e2-3dbi-cone-58p6")),
    "patch_design": ("rectangular patch closed-form design (Hammerstad fringing)",
                     ("balanis-ex14-1-patch-width-11p86", "balanis-ex14-1-patch-length-9p06")),
    "patch_two_slot": ("two-slot (cavity TM010) patch pattern and directivity", ("s8-ch10-two-slot-6p25",)),
    "pointing": ("pointing loss 12 (theta/theta_3dB)^2", ("pointing-half-beamwidth-3db",)),
    "polarisation": ("polarisation mismatch from two axial ratios", ("pol-linear-circular-3p01", "s8-ch08-ar3-ar1-0p225")),
    "mismatch": ("mismatch loss and return loss from VSWR", ("vswr-2-mismatch-0p512",)),
    "body_gain": ("attitude-dependent gain of switched or split antennas on the body", ("s8-ch03-sphere-below-3dbi-0p521",)),
    "stats": ("worst case, RSS, mean - n sigma and Monte Carlo margin", ("s8-ch03-mean-2sigma-23p18",)),
    "contacts": ("SGP4 station contacts (GMST rotation, WGS-84 stations)", ("s8-ch02-passes-48h-103",)),
    "data_volume": ("data volume per pass and per day through the rate ladder", ("ttc-low-pass-volume-926kb",)),
}


def benchmark_ids(directory: Path = BENCH_DIR) -> set[str]:
    return {b.id for b in bench.load_dir(directory)} if directory.is_dir() else set()


def status(method: str, available: set[str] | None = None) -> str:
    ids = METHODS[method][1]
    have = benchmark_ids() if available is None else available
    return "benchmarked" if any(i in have for i in ids) else "engineering estimate"


def table(results=None) -> list[tuple[str, str, str, str]]:
    """(method, description, benchmarks, status); with bench results a method passes only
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
