"""Method registry and validation status (TOOL_MAP principle 6).

Every method the case runners use is listed here with the benchmark files that validate it.
A method's status comes from running those benchmarks (once per process):

* ``validated``           at least one passing benchmark of status ``V`` (a published,
                          open case read on the date in the file);
* ``closed form``         no published case, but a passing benchmark of status
                          ``closed form`` (an exact identity or limit);
* ``engineering estimate`` otherwise (only consistency cases, or none). Numbers from such a
                          method are written as ``estimated`` NUMBERS rows and may not close
                          a verification item.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from ._core import bench

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"

METHODS: dict[str, list[str]] = {
    "geometry.nadir": ["simera-ts100-gsd", "simera-ts100-swath", "simera-ts100-fov",
                       "eosat1-gsd-513", "eosat1-swath-flat-513"],
    "geometry.spherical": ["modis-swath-spherical", "modis-edge-view-zenith", "eosat1-swath-spherical-513",
                           "eosat1-edge-cross-gsd-513"],
    "geometry.line_rate": ["eosat1-line-rate-450-payload-yaml", "eosat1-line-rate-matched-513",
                           "spacecdf-ground-speed-513", "tudelft-800km-ground-track-period"],
    "geometry.geolocation": ["closed-form-geolocation-45deg", "eosat1-geolocation-fine-point"],
    "radiometry.photons": ["emva1288-eq4-photons"],
    "radiometry.camera_equation": ["closed-form-cone-ratio-f2p8", "eosat1-signal-443-hand"],
    "radiometry.snr": ["flir-imx425-snrmax-high", "flir-imx425-threshold-low",
                       "eosat1-snr-443-full"],
    "mtf.diffraction": ["imatest-diffraction-mtf50", "imatest-diffraction-mtf30",
                        "imatest-diffraction-mtf90", "eosat1-diffraction-865-nyquist"],
    "mtf.detector": ["closed-form-detector-nyquist"],
    "mtf.smear": ["closed-form-smear-one-pixel", "eosat1-smear-nyquist"],
    "mtf.jitter": ["closed-form-jitter-gauss", "eosat1-jitter-sine-limit"],
    "mtf.system": ["eosat1-mtf-system-443-across", "eosat1-mtf-system-865-along"],
    "datavol.raw": ["closed-form-raw-rate", "eosat1-raw-rate-244", "eosat1-frame-bytes",
                    "o1-dump-time-4mib"],
    "datavol.compressed": [],
}

LABELS = ("validated", "closed form", "engineering estimate")

# methods whose numbers rest on an allocation or an input ratio, whatever their benchmarks say
ALWAYS_ESTIMATE = {"datavol.compressed"}


@lru_cache(maxsize=1)
def results() -> dict[str, bench.BenchResult]:
    return {r.case.id: r for r in bench.run(bench.load_dir(BENCH_DIR))}


def status(method: str) -> str:
    if method in ALWAYS_ESTIMATE:
        return "engineering estimate"
    res = results()
    passing = [res[i] for i in METHODS[method] if i in res and res[i].passed]
    if any(str(r.case.status) == "V" for r in passing):
        return "validated"
    if any(str(r.case.status) == "closed form" for r in passing):
        return "closed form"
    return "engineering estimate"


def table() -> list[dict]:
    res = results()
    out = []
    for m, ids in METHODS.items():
        out.append({"method": m, "status": status(m),
                    "benchmarks": [f"{i} ({res[i].case.status}, {'pass' if res[i].passed else 'FAIL'})"
                                   if i in res else f"{i} (missing)" for i in ids]})
    return out


def kind_for(method: str) -> str:
    """NUMBERS row kind for a number produced by ``method``."""
    return "calculated" if status(method) != "engineering estimate" else "estimated"
