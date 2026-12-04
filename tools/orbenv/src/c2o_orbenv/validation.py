"""Benchmarks, the D3 reproduction table and the VALIDATION.md text.

``c2o-orbenv validate --report md --write VALIDATION.md`` regenerates the file.
Benchmarks that need an optional package (pymsis, spacecdf-common) are reported
as "not run" when it is missing, never as passed.
"""
from __future__ import annotations

import json
import platform
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml

from . import __version__
from ._core import bench

PKG = Path(__file__).resolve().parent
ROOT = PKG.parents[1]
BENCH_DIR = ROOT / "benchmarks"
EXAMPLES = ROOT / "examples" / "eosat1"


@dataclass
class Outcome:
    case: bench.Benchmark
    ran: bool
    passed: bool
    value: float | None = None
    reason: str = ""
    result: bench.BenchResult | None = None


def run_all(directory: Path = BENCH_DIR) -> list[Outcome]:
    out = []
    for c in bench.load_dir(directory):
        try:
            r = c.run()
            out.append(Outcome(c, True, r.passed, r.value, result=r))
        except ImportError as exc:      # pymsis or spacecdf-common missing
            out.append(Outcome(c, False, False, None, str(exc).split(":")[0]))
    return out


# ------------------------------------------------------------------ D3 reproduction
def example_results(eosat1_root=None) -> dict:
    """Results of the EOSAT-1 example cases (run once per config root and process)."""
    return _example_results(str(eosat1_root) if eosat1_root else "")


@lru_cache(maxsize=4)
def _example_results(root: str) -> dict:
    from .cases import run_case
    return {k: run_case(EXAMPLES / f"eosat1_{k}.yaml", root or None).data
            for k in ("density", "ao", "lifetime", "lifetime_cira")}


def _pt(d, h, f, key):
    for p in d["density"]["points"]:
        if abs(p["h_km"] - h) < 1e-9 and p["f107"] == f:
            return p[key]
    raise KeyError((h, f, key))


def _ao(d, f, *path):
    x = d["ao"]["constant"][f"F{f}"]
    for k in path:
        x = x[k]
    return x


def _life(d, scen, h, B):
    return d["lifetime"]["lifetimes"][f"{scen}|h{h:g}|B{B:g}"]["lifetime_yr"]


def _ratio(d, f, face):
    return _ao(d, f, "ratio_to_ram", face)


# (D3 id, quantity, D3 value, unit, getter, relative tolerance)
D3_REFS = [
    ("N10-01", "rho 505.8 km, F10.7 70", 9.902e-14, "kg/m3", lambda d: _pt(d, 505.8, 70, "rho_kg_m3"), 1e-3),
    ("N10-02", "rho 505.8 km, F10.7 140", 6.175e-13, "kg/m3", lambda d: _pt(d, 505.8, 140, "rho_kg_m3"), 1e-3),
    ("N10-03", "rho 505.8 km, F10.7 200", 1.532e-12, "kg/m3", lambda d: _pt(d, 505.8, 200, "rho_kg_m3"), 1e-3),
    ("R14.1", "rho 513 km, F10.7 70", 8.69e-14, "kg/m3", lambda d: _pt(d, 513, 70, "rho_kg_m3"), 2e-3),
    ("R14.1", "rho 513 km, F10.7 140", 5.54e-13, "kg/m3", lambda d: _pt(d, 513, 140, "rho_kg_m3"), 2e-3),
    ("R14.1", "rho 513 km, F10.7 200", 1.39e-12, "kg/m3", lambda d: _pt(d, 513, 200, "rho_kg_m3"), 2e-3),
    ("N10-04", "n_O 505.8 km, F10.7 140", 2.111e13, "m-3", lambda d: _pt(d, 505.8, 140, "n_O_m3"), 1e-3),
    ("N10-06", "O number fraction 505.8 km, F10.7 70", 0.5989, "-", lambda d: _pt(d, 505.8, 70, "O_number_fraction"), 1e-3),
    ("N10-07", "He number fraction 505.8 km, F10.7 70", 0.3316, "-", lambda d: _pt(d, 505.8, 70, "He_number_fraction"), 1e-3),
    ("N10-08", "O mass fraction 505.8 km, F10.7 70", 0.8445, "-", lambda d: _pt(d, 505.8, 70, "O_mass_fraction"), 1e-3),
    ("N10-09", "O mass fraction 505.8 km, F10.7 140", 0.9093, "-", lambda d: _pt(d, 505.8, 140, "O_mass_fraction"), 1e-3),
    ("R14.6", "scale height 505.8 km, F10.7 140", 65.7, "km", lambda d: _pt(d, 505.8, 140, "scale_height_km"), 1e-3),
    ("R14.20", "track-mean rho, F10.7 70", 7.62e-14, "kg/m3", lambda d: d["density"]["track"]["F70"]["rho"], 2e-3),
    ("R14.21", "track-mean rho, F10.7 140", 4.69e-13, "kg/m3", lambda d: d["density"]["track"]["F140"]["rho"], 2e-3),
    ("R14.22", "track-mean rho, F10.7 200", 1.11e-12, "kg/m3", lambda d: d["density"]["track"]["F200"]["rho"], 5e-3),
    ("N10-13", "ram AO flux, F10.7 70", 1.855e12, "cm-2 s-1", lambda d: _ao(d, 70, "flux_cm2_s", "+X (ram)"), 1e-3),
    ("N10-14", "ram AO flux, F10.7 140", 1.227e13, "cm-2 s-1", lambda d: _ao(d, 140, "flux_cm2_s", "+X (ram)"), 1e-3),
    ("N10-15", "ram AO flux, F10.7 200", 2.862e13, "cm-2 s-1", lambda d: _ao(d, 200, "flux_cm2_s", "+X (ram)"), 1e-3),
    ("N10-16", "+Y / ram, F10.7 140", 0.04788, "-", lambda d: _ratio(d, 140, "+Y"), 1e-3),
    ("N10-17", "-Y / ram, F10.7 140", 0.03736, "-", lambda d: _ratio(d, 140, "-Y (sun side)"), 1e-3),
    ("N10-18", "-Z / ram, F10.7 140", 0.03812, "-", lambda d: _ratio(d, 140, "-Z (nadir)"), 1e-3),
    ("N10-19", "wing back / ram, F10.7 140", 0.3354, "-", lambda d: _ratio(d, 140, "wing back"), 1e-3),
    ("N10-19", "wing front / ram, F10.7 140", 0.273, "-", lambda d: _ratio(d, 140, "wing front"), 2e-3),
    ("N10-27", "2-yr ram fluence, F10.7 70", 1.171e20, "cm-2", lambda d: _ao(d, 70, "fluence_cm2", "+X (ram)"), 1e-3),
    ("N10-28", "2-yr ram fluence, F10.7 140", 7.745e20, "cm-2", lambda d: _ao(d, 140, "fluence_cm2", "+X (ram)"), 1e-3),
    ("N10-29", "2-yr ram fluence, F10.7 200", 1.806e21, "cm-2", lambda d: _ao(d, 200, "fluence_cm2", "+X (ram)"), 1e-3),
    ("N10-30", "2-yr wing-back fluence, F10.7 140", 2.598e20, "cm-2", lambda d: _ao(d, 140, "fluence_cm2", "wing back"), 1e-3),
    ("N10-32", "2-yr -Z fluence, F10.7 140", 2.952e19, "cm-2", lambda d: _ao(d, 140, "fluence_cm2", "-Z (nadir)"), 1e-3),
    ("N10-33", "2-yr ram fluence, SWPC predicted (table route)", 5.432e20, "cm-2",
     lambda d: d["ao"]["forecast"]["predicted_f10.7"]["fluence_ram_cm2"], 0.02),
    ("N10-35", "2-yr ram fluence, SWPC high75 (table route)", 7.621e20, "cm-2",
     lambda d: d["ao"]["forecast"]["high75_f10.7"]["fluence_ram_cm2"], 0.02),
    ("N10-36", "2-yr ram fluence, SWPC low75 (table route)", 3.594e20, "cm-2",
     lambda d: d["ao"]["forecast"]["low75_f10.7"]["fluence_ram_cm2"], 0.02),
    ("N10-34", "forecast mean F10.7, 2026-08..2028-07", 109.0, "sfu",
     lambda d: d["ao"]["forecast"]["predicted_f10.7"]["mean_f107"], 1e-3),
    ("N10-38b", "CIRA-72 x 0.9 / m_O route over model ram flux", 1.206, "-",
     lambda d: d["ao"]["cira_check"]["ratio_to_model"], 1e-3),
    ("N10-39", "Kapton H recession, ram, F10.7 70", 3.512, "um", lambda d: _ao(d, 70, "erosion_um", "Kapton H", "+X (ram)"), 1e-3),
    ("N10-40", "Kapton H recession, ram, F10.7 140", 23.23, "um", lambda d: _ao(d, 140, "erosion_um", "Kapton H", "+X (ram)"), 1e-3),
    ("N10-41", "Kapton H recession, ram, F10.7 200", 54.18, "um", lambda d: _ao(d, 200, "erosion_um", "Kapton H", "+X (ram)"), 1e-3),
    ("N10-42", "polyethylene recession, ram, F10.7 140", 30.75, "um", lambda d: _ao(d, 140, "erosion_um", "polyethylene", "+X (ram)"), 1e-3),
    ("N10-43", "FEP recession, ram, F10.7 140", 0.2866, "um", lambda d: _ao(d, 140, "erosion_um", "FEP Teflon", "+X (ram)"), 1e-3),
    ("N10-44", "days to erode 25 um Kapton, F10.7 140", 786.0, "d", lambda d: _ao(d, 140, "days_to_erode", "Kapton H"), 1e-3),
    ("R14.11", "life F70, 513 km, B 77.9", 27.76, "yr", lambda d: _life(d, "F70", 513, 77.9), 1e-3),
    ("R14.11", "life F70, 505.8 km, B 77.9", 24.09, "yr", lambda d: _life(d, "F70", 505.8, 77.9), 1e-3),
    ("R14.11", "life F70, 505.8 km, B 21", 6.50, "yr", lambda d: _life(d, "F70", 505.8, 21), 1e-3),
    ("R14.12", "life F140, 513 km, B 77.9", 5.28, "yr", lambda d: _life(d, "F140", 513, 77.9), 1e-3),
    ("R14.12", "life F140, 505.8 km, B 77.9", 4.70, "yr", lambda d: _life(d, "F140", 505.8, 77.9), 1e-3),
    ("R14.12", "life F140, 505.8 km, B 21", 1.27, "yr", lambda d: _life(d, "F140", 505.8, 21), 2e-3),
    ("R14.13", "life F200, 513 km, B 77.9", 2.35, "yr", lambda d: _life(d, "F200", 513, 77.9), 2e-3),
    ("R14.13", "life F200, 505.8 km, B 77.9", 2.12, "yr", lambda d: _life(d, "F200", 505.8, 77.9), 2e-3),
    ("R14.13", "life F200, 505.8 km, B 21", 0.57, "yr", lambda d: _life(d, "F200", 505.8, 21), 5e-3),
    ("R14.F.pred", "life forecast median, 513 km, B 77.9", 10.52, "yr", lambda d: _life(d, "pred", 513, 77.9), 1e-3),
    ("R14.F.pred", "life forecast median, 505.8 km, B 77.9", 9.91, "yr", lambda d: _life(d, "pred", 505.8, 77.9), 1e-3),
    ("R14.F.pred", "life forecast median, 505.8 km, B 21", 2.37, "yr", lambda d: _life(d, "pred", 505.8, 21), 1e-3),
    ("R14.F.high75", "life forecast high75, 513 km, B 77.9", 9.80, "yr", lambda d: _life(d, "high75", 513, 77.9), 1e-3),
    ("R14.F.high75", "life forecast high75, 505.8 km, B 21", 1.51, "yr", lambda d: _life(d, "high75", 505.8, 21), 3e-3),
    ("R14.F.low75", "life forecast low75, 513 km, B 77.9", 11.15, "yr", lambda d: _life(d, "low75", 513, 77.9), 1e-3),
    ("R14.F.low75", "life forecast low75, 505.8 km, B 21", 4.35, "yr", lambda d: _life(d, "low75", 505.8, 21), 1e-3),
    ("R14.F.pred_weak26", "life median then F70, 513 km, B 77.9", 22.71, "yr", lambda d: _life(d, "pred_weak26", 513, 77.9), 1e-3),
    ("R14.F.pred_weak26", "life median then F70, 505.8 km, B 77.9", 19.15, "yr", lambda d: _life(d, "pred_weak26", 505.8, 77.9), 1e-3),
    ("R14.6", "closed-form tau, 505.8 km, F10.7 140", 5.02, "yr", lambda d: d["lifetime"]["closed_form"]["tau_yr"], 1e-3),
    ("R14.6", "closed form vs integration", 6.7, "%", lambda d: d["lifetime"]["closed_form"]["error_pct"], 0.01),
    ("R14.18", "height for 5 yr at F70", 430.5, "km", lambda d: d["lifetime"]["targets"][0]["h_km"], 1e-4),
    ("R14.18", "height for 25 yr at F70", 507.7, "km", lambda d: d["lifetime"]["targets"][1]["h_km"], 1e-4),
    ("R14.18", "height for 5 yr at F140", 509.6, "km", lambda d: d["lifetime"]["targets"][2]["h_km"], 1e-4),
    ("R14.20", "decay rate F70, B 77.9", 1.62, "km/yr", lambda d: d["lifetime"]["makeup"]["F70|B77.9"]["decay_km_yr"], 3e-3),
    ("R14.21", "decay rate F140, B 77.9", 9.94, "km/yr", lambda d: d["lifetime"]["makeup"]["F140|B77.9"]["decay_km_yr"], 1e-3),
    ("R14.22", "decay rate F200, B 77.9", 23.6, "km/yr", lambda d: d["lifetime"]["makeup"]["F200|B77.9"]["decay_km_yr"], 2e-3),
    ("R14.21", "make-up dv/yr F140, B 77.9", 5.61, "m/s", lambda d: d["lifetime"]["makeup"]["F140|B77.9"]["dv_m_s_yr"], 1e-3),
    ("R14.21", "make-up dv/yr F140, B 21", 20.81, "m/s", lambda d: d["lifetime"]["makeup"]["F140|B21"]["dv_m_s_yr"], 1e-3),
    ("R14.22", "make-up dv/yr F200, B 77.9", 13.33, "m/s", lambda d: d["lifetime"]["makeup"]["F200|B77.9"]["dv_m_s_yr"], 1e-3),
    ("H3", "CIRA-72 mean, prop.yaml method", 4.95, "yr", lambda d: d["lifetime_cira"]["lifetimes"]["mean|h513|B77.9"]["lifetime_yr"], 2e-3),
]


def d3_rows(eosat1_root=None) -> list[dict]:
    d = example_results(eosat1_root)
    rows = []
    for rid, q, ref, unit, get, tol in D3_REFS:
        v = float(get(d))
        err = v / ref - 1
        rows.append({"id": rid, "quantity": q, "d3": ref, "tool": v, "unit": unit,
                     "diff_pct": 100 * err, "tol_pct": 100 * tol, "passed": abs(err) <= tol})
    return rows


# ------------------------------------------------------------------ independent routes
ROUTES = [
    ("Global-mean table", "regenerated with pymsis and compared cell by cell; also equals the D3 cache ch14_density_table.npz", "5e-11 in ln rho", "test_orbenv_density.py::test_table_matches_book_cache, ::test_table_regenerates_with_pymsis"),
    ("Global-mean table vs SpaceCDF table (Ap 12)", "two NRLMSIS 2.1 global means with different Ap and grids", "within 10 % at 300-700 km", "test_orbenv_density.py::test_table_vs_spacecdf"),
    ("Scale height", "central difference on the table vs an exponential atmosphere with known H", "exact for the exponential", "test_orbenv_density.py::test_scale_height_exponential"),
    ("NRLMSIS 2.1 / NRLMSISE-00 at 505.8 km", "second model through pymsis (D3 R14.4)", "0.894 / 0.893", "test_orbenv_density.py::test_msis21_over_msise00"),
    ("Drifting-Maxwellian flux", "Monte Carlo of sampled velocities (2e6, seed 3)", "< 0.3 % at cos 1, 0.5, 0", "test_orbenv_ao.py::test_flux_monte_carlo"),
    ("Flux limits", "s -> inf gives n V max(cos,0); s -> 0 gives n <c>/4; tumbling plate -> n V/4", "1e-6", "test_orbenv_ao.py::test_flux_limits"),
    ("Ram fluence", "cold-beam n V t by hand from the track means", "0.2 % (thermal term)", "test_orbenv_ao.py::test_fluence_hand"),
    ("Ram AO flux, second atmosphere", "CIRA-72 x O mass fraction 0.9 / m_O x V (D3 H4 route)", "1.21 (D3 N10-38b)", "test_orbenv_ao.py::test_cira_route"),
    ("Forecast fluence", "pymsis month-by-month with seasonal date shift (D3 method) vs table route", "pymsis route = D3 to 1e-6; table route -0.6 %", "test_orbenv_ao.py::test_forecast_pymsis"),
    ("RK4 lifetime", "adaptive quadrature of B dh / (sqrt(mu a) rho) at constant activity", "< 1e-4 relative", "test_orbenv_lifetime.py::test_rk4_vs_quadrature"),
    ("RK4 lifetime", "closed form tau = H B/(rho sqrt(mu a)) for a pure exponential atmosphere with constant sqrt(a)", "< 0.1 %", "test_orbenv_lifetime.py::test_exponential_closed_form"),
    ("RK4 vs SpaceCDF (Phase A limiting case)", "same density, F10.7 and stop height as decay_lifetime_years", "< 0.5 %", "test_orbenv_lifetime.py::test_spacecdf_limiting_case"),
    ("Make-up delta-v", "v da/(2a) from the decay rate, times (v_rel/v_circ)^2", "1e-9", "test_orbenv_lifetime.py::test_makeup_two_routes"),
    ("D3 scripts", "book functions imported read-only and run on the same inputs", "1e-9 to 1e-6", "test_orbenv_book.py"),
]


def report(results: list[Outcome], fmt: str = "md", eosat1_root=None) -> str:
    rows = d3_rows(eosat1_root)
    if fmt in ("json", "yaml"):
        doc = {"benchmarks": [{"id": o.case.id, "expected": o.case.expected, "value": o.value, "ran": o.ran,
                               "passed": o.passed, "reason": o.reason, "citation": o.case.citation,
                               "status": o.case.status} for o in results],
               "d3": rows}
        return json.dumps(doc, indent=2) if fmt == "json" else yaml.safe_dump(doc, sort_keys=False)
    try:
        from . import msis
        mver = msis.version()
    except ImportError:
        mver = "not installed"
    import numpy, scipy
    ran = [o for o in results if o.ran]
    lines = [
        "# c2o_orbenv validation cases", "",
        f"Generated on {date.today().isoformat()} by `c2o-orbenv validate --report md --write VALIDATION.md` "
        f"(c2o-orbenv {__version__}, Python {platform.python_version()}, numpy {numpy.__version__}, "
        f"scipy {scipy.__version__}, pymsis {mver}). Do not edit by hand.", "",
        "Status column: **V** = source read and confirmed on the date shown (WebFetch of the cited page or "
        "PDF); **consistency** = agreement with a number EOSAT-1's configuration or books/D3 already publishes. "
        "Cases that need an optional package are listed as not run when it is missing.", "",
        "## 1. Benchmark files (`benchmarks/*.yaml`)", "",
        bench.report([o.result for o in ran], "md").rstrip(), ""]
    skipped = [o for o in results if not o.ran]
    if skipped:
        lines += ["Not run: " + "; ".join(f"{o.case.id} ({o.reason})" for o in skipped), ""]
    lines += [
        "## 2. Method status", "",
        "| Method | Benchmark | Status |", "|---|---|---|",
        "| NRLMSIS 2.1 / NRLMSISE-00 point (pymsis route) | pymsis published test vectors | validated |",
        "| Global-mean density table | generated by the pymsis route above; regeneration test; D3 consistency | validated through its generator |",
        "| SpaceCDF density (imported) | none in this tool (SpaceCDF owns it) | comparison only |",
        "| CIRA-72 exponential | prop.yaml consistency only | engineering estimate |",
        "| Drifting-Maxwellian AO flux | Bourassa and Gillis 1992 (mean speed, side-face 4 %) | validated |",
        "| AO along a track with the global-mean table | none (1.32-1.40 x track NRLMSIS for EOSAT-1) | engineering estimate |",
        "| Erosion depth E_y F and yield table | MISSE 2 yields (Banks, Backus, de Groh 2008) | validated (data) |",
        "| RK4 circular decay with the table and observed F10.7 | CanX-7 re-entry (-1.6 %) | validated, see note |",
        "| SpaceCDF decay_lifetime_years (imported) | CanX-7 re-entry (-5 %) | validated, see note |", "",
        "Note on CanX-7: the sail effective-area factor 0.38 is SpaceCDF's calibration on the same flight, so the "
        "case checks the decay chain (density table, F10.7 history, integrator) rather than the area model. "
        "No published lifetime case independent of a calibration was found in this pass.", "",
        "## 3. EOSAT-1 numbers of books/D3 reproduced through the tool API", "",
        "Example cases in `examples/eosat1/` run by this command; `tests/test_orbenv_eosat1.py` asserts every row.", "",
        "| D3 id | Quantity | D3 | Tool | Unit | Diff % | Tol % | Result |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['quantity']} | {r['d3']:.4g} | {r['tool']:.6g} | {r['unit']} | "
                     f"{r['diff_pct']:+.3f} | {r['tol_pct']:g} | {'pass' if r['passed'] else 'FAIL'} |")
    lines += ["", "## 4. Independent-route checks (tests)", "",
              "| Quantity | Second route | Agreement | Test |", "|---|---|---|---|"]
    for q, rte, agr, tst in ROUTES:
        lines.append(f"| {q} | {rte} | {agr} | `{tst}` |")
    lines.append("")
    return "\n".join(lines)
