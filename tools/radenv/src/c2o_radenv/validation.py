"""Benchmark entry points and the VALIDATION.md generator.

Benchmark files (``benchmarks/*.yaml``, schema ``c2o.benchmark/1`` of
c2o_core.bench) call the small functions below with plain keyword inputs.
``report(lang)`` builds the whole VALIDATION.md: the benchmark table, the
status of every method, the independent second routes, the EOSAT-1 numbers of
books/D3 reproduced through the tool, and the comparison of the D3 dose-depth
method with SHIELDOSE-2.
"""
from __future__ import annotations

import platform
from datetime import date
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

from . import __version__, ddd, dose, sector, see, solar, stopping
from ._core import bench, i18n

PKG = Path(__file__).resolve().parent
ROOT = PKG.parents[1]
BENCH_DIR = ROOT / "benchmarks"
EXAMPLES = ROOT / "examples" / "eosat1"
REFERENCE = EXAMPLES / "d3_reference_numbers.yaml"


# ------------------------------------------------------------------ benchmark functions
def csda_range(prog: str, mat: str, E_mev: float) -> float:
    return float(stopping.table(prog, mat).range(E_mev))


def threshold_energy(prog: str, mat: str, t_g_cm2: float) -> float:
    return stopping.table(prog, mat).threshold(t_g_cm2)


def mev_per_pc() -> float:
    return stopping.mev_per_pc()


def esp(E_mev: float, cl: float, years: float) -> float:
    return solar.esp_fluence(E_mev, years, cl)


def cutoff_gv(L: float) -> float:
    return float(solar.stormer_cutoff_gv(L))


def rigidity_gv(E_mev: float) -> float:
    return float(solar.proton_rigidity_gv(E_mev))


def niel_value(particle: str, material: str, E_mev: float) -> float:
    return float(ddd.niel(E_mev, particle, material))


def step_rate(L: float, L0: float) -> float:
    """Thin-plate heavy-ion rate of a unit step cross section, by the tool's
    numerical integral (compared with the closed form s0/2 (L/L0)^2)."""
    let = see.LetSpectrum(np.array([L]), np.array([1.0]))
    return see.heavy_ion_rate(let, lambda x: np.where(x > L0, 1.0, 0.0), nmu=20000)


def six_face_sum(hx: float, hy: float, hz: float) -> float:
    return sum(sector.six_face_fractions((hx, hy, hz)).values())


@lru_cache(maxsize=None)
def _env(years: float, cl: float):
    return dose.environment(years, cl)


@lru_cache(maxsize=None)
def _dd(years: float, cl: float, method: str):
    return dose.dose_depth(_env(years, cl), dose.DEPTHS_MM, method)


def eosat1_dose(component: str, depth_mm: float, years: float = 3.0, cl: float = 0.95,
                method: str = "csda") -> float:
    """EOSAT-1 solid-sphere dose component (p, e, s, brem, total) at a tabulated depth."""
    return _dd(years, cl, method).at_mm(depth_mm)[component]


@lru_cache(maxsize=None)
def _case(name: str):
    from .cases import run_case
    return run_case(EXAMPLES / name)


def eosat1_case_value(case: str, key: str) -> float:
    return float(_case(case).get(key))


# ------------------------------------------------------------------ report
def reference_numbers() -> list[dict]:
    doc = yaml.safe_load(REFERENCE.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.radenv.reference/1":
        raise ValueError(f"{REFERENCE}: schema must be c2o.radenv.reference/1")
    return doc["numbers"]


def check_reference(item: dict) -> tuple[float, bool, float]:
    got = eosat1_case_value(item["case"], item["key"])
    exp = float(item["value"])
    rel = abs(got / exp - 1) if exp else abs(got)
    return got, rel <= float(item["rel_tol"]), rel


def shieldose2_comparison(years: float = 3.0, cl: float = 0.95) -> list[list]:
    sd = dose.eosat1_shieldose2(years, cl)
    cs = _dd(years, cl, "csda")
    rows = []
    for mm in (1.0, 2.5, 5.0, 10.0):
        j = int(np.argmin(np.abs(sd["depth_mm"] - mm)))
        c = cs.at_mm(mm)
        s = {k: float(v[j]) for k, v in sd["sphere"].items()}
        rows.append([f"{mm:g}", f"{c['p']:.0f} / {s['p']:.0f}", f"{c['s']:.0f} / {s['solar']:.0f}",
                     f"{c['e']:.0f} / {s['e']:.0f}", f"{c['brem']:.1f} / {s['brem']:.1f}",
                     f"{c['total']:.0f} / {s['total']:.0f}", f"{c['total']/s['total']:.2f}",
                     f"{c['slab_semi']:.0f} / {float(sd['semi_infinite']['total'][j]):.0f}"])
    return rows


def _table(head, rows) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return out


SECOND_ROUTES = [
    ("CSDA range tables", "Bethe formula without shell/density corrections vs PSTAR, Al and Si, 10-300 MeV", "within 2 %",
     "test_radenv_stopping.py::test_bethe_second_route"),
    ("Residual energy after a wall", "explicit integration of dE/dx = -S(E) vs range-table inversion", "rel. 1e-3",
     "test_radenv_stopping.py::test_residual_two_routes"),
    ("Dose of a monoenergetic fluence", "1.602e-8 x Phi x S by hand (D3 5-16: 1579 rad)", "rel. 1e-3",
     "test_radenv_stopping.py::test_fluence_to_dose"),
    ("Orbit-average spectra", "regenerated with IRBEM from the TLE (when installed); D3 ch06_spectra.json", "rel. 1e-8",
     "test_radenv_spectra.py"),
    ("Differential spectrum", "re-integrated differential spectrum equals the integral table", "1 %",
     "test_radenv_spectra.py::test_differential_reintegrates"),
    ("ESP model", "ECSS Table I-4, 8 entries; lognormal limit cl = 0.5 gives the median", "0.3 %",
     "test_radenv_solar.py"),
    ("Transmission", "limiting cases: all samples on open lines -> 1; L = 1 everywhere -> 0 below 16 GV", "exact",
     "test_radenv_solar.py::test_transmission_limits"),
    ("Proton dose term", "penetrating fluence x mean residual stopping power (D3 6-18); SHIELDOSE-2", "rel. 1e-9; 10 %",
     "test_radenv_dose.py"),
    ("Slab from sphere", "slab of a power-law sphere curve D = x^-k equals the closed form x^-k / (2 (k+1))", "0.5 %",
     "test_radenv_dose.py::test_slab_closed_form"),
    ("Sector dose", "uniform spherical shell (box walls equal, no boxes, cube) bounded by sphere at the wall and at sqrt3 x wall; "
     "six-face solid angles sum to 1; 1800 vs 10 000 rays", "bounds; 1e-12; 1 %", "test_radenv_sector.py"),
    ("Heavy-ion rate", "step cross section closed form; Monte Carlo of isotropic tracks through a thin plate", "1e-4; 1 %",
     "test_radenv_see.py"),
    ("Proton SEE rate", "orbit-average rate vs a single-thickness shield bound (rays all at the minimum path)", "bound",
     "test_radenv_see.py"),
    ("EDAC", "Monte Carlo of upsets into words vs lam^2 T Y / (2W)", "statistical (3 sigma)", "test_radenv_see.py"),
    ("DDD", "normal-incidence front-side proton DDD is below the slab (cosine-integrated) value; bare-cell limit", "bounds",
     "test_radenv_ddd.py"),
    ("Weibull fit", "recovers the parameters of noise-free synthetic data", "1 %", "test_radenv_see.py"),
    ("SpaceCDF Phase A limit", "spacecdf_common.physics.radiation screening TID at 513 km, 97.4 deg, 2.5 mm, 3 yr is within "
     "a factor 2 of the solid-sphere dose (consistency only; it is a fit)", "factor 2",
     "test_radenv_cases_cli.py::test_spacecdf_phase_a_consistency"),
]


def report(lang: str | None = None) -> str:
    """The whole VALIDATION.md (Markdown)."""
    results = bench.run(bench.load_dir(BENCH_DIR))
    npass = sum(r.passed for r in results)
    out = [f"# c2o_radenv validation cases", "",
           f"Generated by `c2o-radenv validate --report md` (version {__version__}, Python "
           f"{platform.python_version()}, numpy {np.__version__}) on {date.today().isoformat()}. "
           f"Benchmarks: {npass} of {len(results)} pass.", "",
           "Status column: **V** = source read and confirmed (date given); **closed form** = no "
           "external source needed; **consistency** = agreement with a number books/D3 publishes; "
           "**program** = an open reference program run on the same inputs.", "",
           "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(results, "md").rstrip(), ""]
    out += ["## 2. Method status (TOOL_MAP principle 6)", "",
            "A method without a passing published benchmark is labelled *engineering estimate* in every "
            "result it produces (`methods` in the JSON/YAML output) and may not close a verification item.", ""]
    from .cases import METHOD_STATUS
    out += _table(["method", "status", "basis"], [[k, v[0], v[1]] for k, v in METHOD_STATUS.items()])
    out += ["", "## 3. Independent second routes (tests)", ""]
    out += _table(["quantity", "second route", "agreement", "test"], SECOND_ROUTES)
    out += ["", "## 4. EOSAT-1 numbers of books/D3 reproduced through the tool", "",
            f"From `examples/eosat1/` cases; reference values and tolerances in `{REFERENCE.name}`.", ""]
    rows = []
    for it in reference_numbers():
        got, ok, rel = check_reference(it)
        rows.append([it["id"], it["label"], f"{float(it['value']):.4g}", f"{got:.4g}", f"{100*rel:.3f} %",
                     f"{100*float(it['rel_tol']):g} %", "pass" if ok else "FAIL"])
    out += _table(["D3 number", "quantity", "book", "tool", "difference", "tolerance", "result"], rows)
    out += ["", "## 5. D3 dose-depth method against SHIELDOSE-2 (D3 Appendix C case R7)", "",
            "Solid sphere, EOSAT-1 baseline (AP-8 MIN, AE-8 MAX, ESP 95 % transmitted, 3 years), rad(Si). "
            "Each cell: D3 CSDA method / SHIELDOSE-2 v2.10 (IRBEM, INUC = 1, sphere column doubled to 4 pi).", ""]
    out += _table(["depth mm Al", "trapped p", "solar p", "trapped e", "brems", "total", "ratio CSDA/SD2",
                   "semi-inf. slab"], shieldose2_comparison())
    out += ["", "Findings (for the D3 editor; the book is not edited by this tool):", "",
            "* Protons agree within 10 % (trapped -4 %, solar -8 % at 2.5 mm): the proton route is validated.",
            "* The CSDA electron term is 1.3 to 1.6 times SHIELDOSE-2 between 1 and 5 mm, so the D3 total at "
            "2.5 mm (6.82 krad) is 1.35 times SHIELDOSE-2 (5.06 krad). The D3 Appendix C R7 tolerance of 25 % "
            "is not met at 1 to 5 mm; the book's method is conservative there, as Chapter 6 says. At 10 mm the "
            "electron term no longer matters and the total ratio is 0.93, because the CSDA proton terms are "
            "4 to 11 % below SHIELDOSE-2.",
            "* The D3 bremsstrahlung estimate is called an upper bound, but it is about 10 times lower than "
            "SHIELDOSE-2 (2.2 vs 23.6 rad at 2.5 mm). The effect on the total is below 0.5 %.",
            "* D3's 'finite slab' (2 x semi-infinite) is a two-sided slab, not SHIELDOSE-2's finite-slab "
            "geometry (transmission surface of a one-sided slab); the tool reports it as `slab_two_sided`.",
            ""]
    out += ["## 6. References checked for this tool", "",
            "* ECSS-E-ST-10-04C Rev.1, *Space environment*, 15 June 2020, "
            "<https://ecss.nl/standard/ecss-e-st-10-04c-rev-1-space-environment-15-june-2020/>: Table B-8 rows "
            "(>1, >10, >30, >100 MeV) and the eight Table I-4 values read from the PDF on 2026-12-04 (V).",
            "* Seltzer, S. M., *Updated Calculations for Routine Space-Shielding Radiation Dose Estimates: "
            "SHIELDOSE-2*, NISTIR 5477, NIST, December 1994, <https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir5477.pdf> "
            "(V 2026-12-04: the report gives figures and sample-file names but no numerical dose table, so "
            "SHIELDOSE-2 is used as a program, not as a printed benchmark).",
            "* Berger, M. J., Coursey, J. S., Zucker, M. A., Chang, J., *ESTAR, PSTAR and ASTAR: Computer Programs "
            "for Calculating Stopping-Power and Range Tables for Electrons, Protons and Helium Ions*, NIST SRD 124, "
            "<https://physics.nist.gov/PhysRefData/Star/Text/PSTAR.html>: values from the program output cached by "
            "books/D3 on 2026-12-01; an automated re-query on 2026-12-04 was refused by the NIST form (not re-verified).",
            "* ECSS-E-HB-10-12A (2010) NIEL tables and eq. 15, as transcribed and checked by books/D3 (SOURCES_ch05, ch08); "
            "not re-read for this tool.",
            "* IRBEM library (LGPL-3.0-or-later) as shipped in SpacePy 0.7.0: used to generate the shipped tables and "
            "as the optional runtime route; never copied into tools/.", ""]
    return "\n".join(out)
